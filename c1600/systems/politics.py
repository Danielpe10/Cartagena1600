"""
c1600/systems/politics.py -- debts, gifts, cases before the Governor, and what he grants (docs/core/POLITICS_DESIGN.md).

State and rules only, like messages.py and intel.py: the book records who owes whom, who gave
what to whom, which cases wait before the Governor and what he granted or took away. Money and
goods are moved by agent_actions and the engine, which call this book to record it.

Facts, not verdicts. The one number derived here is `favour`: the gifts a house gave the Governor,
fading with time. It is never shown to a house; a rule-driven Governor uses it to order his
docket and to choose whom to oblige, and an agent Governor reads the gifts themselves.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from c1600.sim import config

CROWN = "La Real Hacienda"          # creditor of fines; receiver of seizures made for the Crown
GOVERNOR = "El Gobernador"
LICENCES = ("trade", "industry", "farm")
LICENCE_ES = {"trade": "licencia de comercio", "industry": "licencia de obraje", "farm": "licencia de labranza"}
BUILDING = "edificio: "             # a grant's `what` for a building revoked to the Crown (E83): "edificio: algodonal"


def _what(what: str) -> str:
    """A grant's subject for a briefing: a licence's name, or a revoked building's."""
    return "building, the {} (to the Crown)".format(what[len(BUILDING):]) if str(what).startswith(BUILDING) \
        else LICENCE_ES.get(what, what)

DEFAULTS = {
    "LOAN_MIN": 10.0,                   # smallest loan that may be offered
    "LOAN_MAX_SHARE": 0.30,             # a lender may lend at most this share of its cash in one loan
    "LOAN_MAX_RATE": 0.10,              # interest per turn
    "LOAN_MAX_TURNS": 24,
    "LOAN_RESERVE": 20.0,               # a borrower never pays below this much cash (as the rule loans)
    "GIFT_MAX_SHARE": 0.25,             # of the giver's cash
    "GIFTS_PER_TURN": 1,
    "FAVOUR_HALF_LIFE": 8.0,            # turns for a gift to the Governor to count half
    "GOV_HEAR_PER_TURN": 2,             # cases and petitions the Governor takes up a turn
    "GOV_ACTS_PER_TURN": 3,             # GRANT / REVOKE / SEIZE / FINE / PARDON / DISMISS a turn
    "GOV_FINE_MAX": 500.0,              # largest fine or Crown seizure in one order
    "GOV_RULE_FAVOUR_GRANT": 25.0,      # a rule Governor grants a heard petition at or above this favour
    "GOV_RULE_SHELVE_MARGIN": 10.0,     # ... and lets a debt lie when the debtor stands this much better
    "GOV_RULE_FAVOUR_LICENCE": 60.0,    # ... and grants a trade licence to a house this favoured
    "SMUGGLE_PRICE_MULT": 1.0,          # contraband costs FOB x this (a legal import: FOB x IMPORT_MARKUP_FACTOR x (1 + tariff))
    "SMUGGLE_MAX_QTY": 40,
    "SMUGGLE_MAX_SHARE": 0.5,           # of the smuggler's cash
    "SMUGGLE_DETECT": 0.15,             # chance the Crown's officers catch a landing
    "SMUGGLE_SHIELD": 50.0,             # favour that halves that chance (the officers look away)
    "SMUGGLE_FINE_MULT": 1.0,           # fine on discovery: this x what the goods cost
    "SMUGGLE_MEMORY": 8,                # turns an inquiry can reach back
    "DENOUNCE_FALSE_FINE": 60.0,        # paid by an accuser whose denunciation the inquiry does not bear out
    "DEMAND_GRACE": 1,                  # turns past due before a rule-driven creditor demands
    "DEMAND_RETRY": 4,                  # turns after a dismissal before the same demand may be filed again
    "RULE_LEND_RATE_MIN": 0.02,         # a rule-driven house lends at no less than this
    "RULE_BORROW_RATE_MAX": 0.06,       # ... and borrows at no more than this
    "RULE_BORROW_CASH": 60.0,           # ... and only when its cash is under this
}


def _cfg(key: str):
    return getattr(config, key, DEFAULTS[key])


class PoliticsBook:
    def __init__(self) -> None:
        self.next_id = 1
        self.loans: Dict[int, dict] = {}            # every loan; open ones have status "open"
        self.gifts: List[dict] = []                 # {"turn", "from", "to", "amount"}
        self.cases: Dict[int, dict] = {}            # demands of payment, before the Governor
        self.grants: List[dict] = []                # licences granted and revoked
        self.impounded: Dict[str, Dict[str, float]] = {}   # goods the Crown holds, by house taken from
        self.acts: Dict[int, int] = {}              # Governor's acts by turn (rate gate)
        self.contraband: List[dict] = []            # landings off the books; known only to the smuggler until found
        self.convictions: List[dict] = []           # {"turn", "house", "spent"}: a cause for one revocation (E83)
        self.events: List[dict] = []                # since the last snapshot

    # ---- ids and events
    def _id(self) -> int:
        i = self.next_id
        self.next_id += 1
        return i

    def _ev(self, turn: int, kind: str, **kw: Any) -> dict:
        e = dict(kw, turn=turn, kind=kind)
        self.events.append(e)
        return e

    # ---- loans
    def lend(self, turn: int, lender: str, borrower: str, amount: float, rate: float, due: Optional[int],
             kind: str, lender_id: Any = None) -> dict:
        loan = {"id": self._id(), "lender": lender, "lender_id": lender_id, "borrower": borrower,
                "principal": round(amount, 2), "principal_left": round(amount, 2), "balance": round(amount, 2), "rate": rate, "issued": turn,
                "due": due, "kind": kind, "status": "open", "paid": 0.0}
        self.loans[loan["id"]] = loan
        self._ev(turn, "fined" if kind == "fine" else "lent", id=loan["id"], lender=lender, borrower=borrower,
                 amount=loan["principal"], rate=rate, due=due, loan_kind=kind)
        return loan

    def open_loans(self) -> List[dict]:
        return [l for l in self.loans.values() if l["status"] == "open"]

    def owed_by(self, name: str, lender: Optional[str] = None) -> List[dict]:
        return sorted([l for l in self.open_loans() if l["borrower"] == name and (lender is None or l["lender"] == lender)],
                      key=lambda l: l["id"])

    def owed_to(self, name: str, borrower: Optional[str] = None) -> List[dict]:
        return sorted([l for l in self.open_loans() if l["lender"] == name and (borrower is None or l["borrower"] == borrower)],
                      key=lambda l: l["id"])

    def overdue(self, loan: dict, turn: int) -> bool:
        return loan["status"] == "open" and loan["due"] is not None and turn > loan["due"] and loan["balance"] > 1.0

    @staticmethod
    def _principal_left(loan: dict) -> float:
        """Principal still owed (a loan from an older save: what of the balance is not above the principal)."""
        return float(loan.get("principal_left", min(loan["balance"], loan["principal"])))

    def accrue(self, loan: dict) -> float:
        """Simple interest (ruled 2026-12-04, E18): charged on the principal still owed, never on interest
        unpaid. Before, it was charged on the whole balance, so a house that paid nothing owed interest
        on its interest and the book kept growing. A loan from an older save gets its principal
        fixed here once, so it does not creep back up to the principal."""
        loan["principal_left"] = self._principal_left(loan)
        interest = round(loan["principal_left"] * loan["rate"], 2)
        loan["balance"] = round(loan["balance"] + interest, 2)
        return interest

    def pay(self, loan: dict, amount: float, turn: int, how: str = "paid") -> None:
        if amount <= 0:
            return
        left = self._principal_left(loan)
        to_principal = max(0.0, amount - max(0.0, loan["balance"] - left))   # interest owed is paid first
        loan["principal_left"] = round(max(0.0, left - to_principal), 2)
        loan["balance"] = round(loan["balance"] - amount, 2)
        loan["paid"] = round(loan["paid"] + amount, 2)
        if loan["balance"] <= 1.0:
            loan["status"] = "paid"
            self._ev(turn, "paid_off", id=loan["id"], lender=loan["lender"], borrower=loan["borrower"],
                     amount=round(amount, 2), how=how, loan_kind=loan["kind"])
        elif how != "paid":            # instalments under the rule are not news; seizures and settlements are
            self._ev(turn, "paid", id=loan["id"], lender=loan["lender"], borrower=loan["borrower"],
                     amount=round(amount, 2), how=how, balance=loan["balance"], loan_kind=loan["kind"])

    def close(self, loan: dict, turn: int, status: str, why: str = "") -> None:
        """status: written_off (bankruptcy), forgiven (creditor), pardoned (Crown), comiso (a building revoked for it, E83)."""
        if loan["status"] != "open":
            return
        loan["status"] = status
        self._ev(turn, status, id=loan["id"], lender=loan["lender"], borrower=loan["borrower"],
                 amount=loan["balance"], why=why, loan_kind=loan["kind"])

    def view(self, name: str) -> List[dict]:
        """What an agent carries as `_active_loans` (serialized for the screen and the brain)."""
        return [{"id": l["id"], "lender_id": l["lender_id"], "lender": l["lender"], "balance": l["balance"],
                 "rate": l["rate"], "issued_turn": l["issued"], "due": l["due"], "kind": l["kind"]}
                for l in self.owed_by(name)]

    # ---- gifts and favour
    def gift(self, turn: int, frm: str, to: str, amount: float) -> None:
        self.gifts.append({"turn": turn, "from": frm, "to": to, "amount": round(amount, 2)})
        self.gifts = self.gifts[-400:]
        self._ev(turn, "gift", frm=frm, to=to, amount=round(amount, 2))

    def gifts_this_turn(self, name: str, turn: int) -> int:
        return sum(1 for g in self.gifts if g["from"] == name and g["turn"] == turn)

    def regard(self, frm: str, to: str, turn: int) -> float:
        """Gifts from one party to another, fading with time (half-life FAVOUR_HALF_LIFE turns)."""
        h = float(_cfg("FAVOUR_HALF_LIFE"))
        return sum(g["amount"] * 0.5 ** (max(0, turn - g["turn"]) / h) for g in self.gifts
                   if g["from"] == frm and g["to"] == to)

    def favour(self, house: str, turn: int) -> float:
        return self.regard(house, GOVERNOR, turn)

    # ---- cases
    def file_case(self, turn: int, by: str, against: str, amount: float, kind: str = "debt") -> dict:
        c = {"id": self._id(), "by": by, "against": against, "amount": round(amount, 2), "filed": turn, "status": "open", "kind": kind}
        self.cases[c["id"]] = c
        self._ev(turn, "demanded" if kind == "debt" else "denounced", id=c["id"], by=by, against=against, amount=c["amount"])
        return c

    # ---- contraband
    def land(self, turn: int, house: str, good: str, qty: float, cost: float) -> dict:
        r = {"id": self._id(), "turn": turn, "house": house, "good": good, "qty": round(qty, 3), "cost": round(cost, 2), "status": "hidden"}
        self.contraband.append(r)
        self.contraband = self.contraband[-300:]
        self._ev(turn, "smuggled", house=house, good=good, qty=r["qty"], cost=r["cost"], private=True)
        return r

    def hidden(self, house: str, turn: int) -> List[dict]:
        reach = int(_cfg("SMUGGLE_MEMORY"))
        return [r for r in self.contraband if r["house"] == house and r["status"] == "hidden" and turn - r["turn"] <= reach]

    def open_cases(self) -> List[dict]:
        return [c for c in self.cases.values() if c["status"] == "open"]

    def close_case(self, case: dict, turn: int, outcome: str, note: str = "") -> None:
        case["status"], case["closed"], case["note"] = outcome, turn, note
        self._ev(turn, "case_" + outcome, id=case["id"], by=case["by"], against=case["against"], note=note)

    def docket(self, turn: int, petitions_open: Optional[dict] = None) -> List[dict]:
        """Everything waiting before the Governor, those who stand best with him first, then the oldest."""
        items = [{"kind": "case", "case_kind": c.get("kind", "debt"), "id": c["id"], "house": c["by"], "against": c["against"],
                  "amount": c["amount"], "filed": c["filed"]} for c in self.open_cases()]
        items += [{"kind": "petition", "house": h, "text": p.get("text", ""), "filed": p.get("turn", 0)}
                  for h, p in (petitions_open or {}).items()]
        for it in items:
            it["favour"] = round(self.favour(it["house"], turn), 2)
        # The city's own petition, carried in its Cabildo, is heard before any house's (cabildo.py, RESOLVE).
        items.sort(key=lambda it: (it["house"] != "El Cabildo", -it["favour"], it["filed"], it["house"], it.get("id", 0)))
        return items

    def heard(self, turn: int, petitions_open: Optional[dict] = None) -> List[dict]:
        return self.docket(turn, petitions_open)[:int(_cfg("GOV_HEAR_PER_TURN"))]

    # ---- the Governor's acts
    def act(self, turn: int) -> None:
        self.acts = {turn: self.acts.get(turn, 0) + 1}

    def acts_left(self, turn: int) -> int:
        return int(_cfg("GOV_ACTS_PER_TURN")) - self.acts.get(turn, 0)

    def grant(self, turn: int, house: str, what: str, revoked: bool = False, why: str = "") -> None:
        self.grants.append({"turn": turn, "house": house, "what": what, "revoked": revoked, "why": why})
        self.grants = self.grants[-100:]
        self._ev(turn, "revoked" if revoked else "granted", house=house, what=what, why=why)

    # ---- revocation for cause (E38, E83; config.CROWN_REVOKE_ON)
    def _convictions(self) -> List[dict]:
        return self.__dict__.setdefault("convictions", [])          # a book saved before E83 has none

    def convicted(self, turn: int, house: str) -> None:
        self._convictions().append({"turn": int(turn), "house": house, "spent": False})

    def open_convictions(self, house: str, turn: int) -> List[dict]:
        """Convictions of this house within REVOKE_CONVICTION_TURNS turns not yet answered by a revocation."""
        reach = int(config.REVOKE_CONVICTION_TURNS)
        return [c for c in self._convictions() if c["house"] == house and not c["spent"] and turn - c["turn"] <= reach]

    def crown_overdue(self, house: str, turn: int) -> List[dict]:
        """Fines this house owes the Crown, unpaid REVOKE_DEBT_TURNS turns or more past their due turn."""
        wait = int(config.REVOKE_DEBT_TURNS)
        return [l for l in self.owed_by(house, CROWN) if l["balance"] > 1.0 and turn - int(l["due"] if l["due"] is not None else l["issued"]) >= wait]

    def _debt_answered(self) -> Dict[str, int]:
        return self.__dict__.setdefault("debt_answered", {})       # house -> turn of its last revocation for debt

    def _crown_took(self) -> Dict[str, int]:
        return self.__dict__.setdefault("crown_took", {})          # house -> buildings the Crown has taken from it

    def crown_emptied(self, house: str) -> bool:
        """The Crown has taken a building from this house: with none left it may still found and bid (Daniel, 2026-12-22)."""
        return self._crown_took().get(house, 0) > 0

    def cause(self, house: str, turn: int) -> Optional[str]:
        """Why the Governor may revoke from this house now: "conviction", "debt" or None. A debt allows one revocation
        every REVOKE_DEBT_TURNS turns while it stays unpaid (Daniel, 2026-12-22)."""
        if self.open_convictions(house, turn):
            return "conviction"
        last = self._debt_answered().get(house)
        if last is not None and turn - last < int(config.REVOKE_DEBT_TURNS):
            return None
        return "debt" if self.crown_overdue(house, turn) else None

    def answer_cause(self, house: str, turn: int, building: bool, value: float = 0.0) -> float:
        """A revocation answers its cause: the oldest open conviction is spent, or else the debt's clock starts again.
        A building taken also clears the house's fines to the Crown, the oldest first, up to the building's
        appraisal `value`; the rest stays owed (Daniel, 2026-12-22). Returns the pesos of fines cleared."""
        open_c = self.open_convictions(house, turn)
        if open_c:
            open_c[0]["spent"] = True
        elif self.crown_overdue(house, turn):
            self._debt_answered()[house] = int(turn)
        if not building:
            return 0.0
        took = self._crown_took()
        took[house] = took.get(house, 0) + 1
        left, cleared = round(float(value), 2), 0.0
        for l in self.owed_by(house, CROWN):
            if left <= 0.005:
                break
            part = round(min(left, l["balance"]), 2)
            if part >= l["balance"] - 0.005:
                self.close(l, turn, "comiso", "edificio revocado")
            else:
                self.pay(l, part, turn, how="comiso")
            left, cleared = round(left - part, 2), round(cleared + part, 2)
        return cleared

    # ---- licence requests before a model Governor (E38, E83; config.LICENCE_REQUESTS_ON)
    def _requests(self) -> Dict[int, dict]:
        return self.__dict__.setdefault("licence_requests", {})    # a book saved before has none

    def request(self, turn: int, house: str, what: dict, fee: float, text: str) -> dict:
        """A house (or the player) asks the Governor for a new business's licence. `what` is what the grant will build;
        the favour it stands at now is what the rule reads if he leaves it unanswered (QA 2026-12-22, F1)."""
        r = {"id": self._id(), "house": house, "what": dict(what), "fee": round(float(fee), 2), "text": text,
             "favour": round(self.favour(house, turn), 2),
             "filed": int(turn), "decide_by": int(turn) + int(config.LICENCE_REQUEST_TURNS), "status": "open"}
        self._requests()[r["id"]] = r
        self._ev(turn, "licence_asked", house=house, id=r["id"], text=text, fee=r["fee"])
        return r

    def open_requests(self) -> List[dict]:
        return sorted((r for r in self._requests().values() if r["status"] == "open"), key=lambda r: (r["filed"], r["id"]))

    def open_request(self, house: str) -> Optional[dict]:
        return next((r for r in self.open_requests() if r["house"] == house), None)

    def answer_request(self, r: dict, turn: int, outcome: str, by: str, note: str = "") -> None:
        """outcome: granted, refused, failed (granted, but a gate failed then). by: the Governor, or the rule."""
        r.update(status=outcome, answered=int(turn), by=by, note=note)
        self._ev(turn, "licence_" + outcome, house=r["house"], id=r["id"], text=r["text"], by=by, note=note)
        done = [x for x in self._requests().values() if x["status"] != "open"]
        for x in sorted(done, key=lambda x: x["id"])[:-int(config.LICENCE_REQUESTS_KEPT)]:
            self._requests().pop(x["id"], None)

    def impound(self, turn: int, house: str, goods: Dict[str, float], cash: float, why: str) -> None:
        held = self.impounded.setdefault(house, {})
        for g, q in goods.items():
            held[g] = round(held.get(g, 0.0) + q, 3)
        self._ev(turn, "seized", house=house, to=CROWN, cash=round(cash, 2),
                 goods={g: round(q, 2) for g, q in goods.items()}, why=why)

    def release(self, house: str) -> Dict[str, float]:
        return self.impounded.pop(house, {})

    # ---- the record
    def snapshot(self, turn: int, petitions_open: Optional[dict] = None) -> dict:
        ev, self.events = self.events, []
        return {"loans": [dict(l) for l in self.open_loans()],
                "cases": [dict(c) for c in self.open_cases()],
                "docket": self.docket(turn, petitions_open),
                "hear": int(_cfg("GOV_HEAR_PER_TURN")),
                "gifts": [dict(g) for g in self.gifts if turn - g["turn"] < 12],
                "grants": [dict(g) for g in self.grants if turn - g["turn"] < 12],
                "impounded": {h: dict(v) for h, v in self.impounded.items()},
                "_mine": self._mine(turn),
                "events": ev}

    def _mine(self, turn: int) -> Dict[str, List[dict]]:
        out: Dict[str, List[dict]] = {}
        for r in self.contraband:
            if turn - r["turn"] < 12:
                out.setdefault(r["house"], []).append(dict(r))
        return out


# ---------------------------------------------------------------------------
# Reading the record: briefing tabs, the ledger between pairs, the chronicle
# ---------------------------------------------------------------------------

def _who(n: str) -> str:
    return "the Crown" if n == CROWN else n


def lines_for(pol: dict, name: str, turn: int) -> List[str]:
    """A house's own debts, cases and gifts. Nobody else's: gifts are seen only by giver and receiver.
    Every list is capped (config.BRIEFING_MAX_*: the largest debts, the first cases in the docket,
    the latest records) and says how many more there are: the briefing has a bound."""
    from c1600.sim.glossary import capped, names, more_line
    pol = pol or {}
    L: List[str] = []
    big = lambda ls: sorted(ls, key=lambda l: (-float(l["balance"]), l["id"]))
    owe, owe_more = capped(big(l for l in pol.get("loans") or [] if l["borrower"] == name), config.BRIEFING_MAX_DEBTS)
    lent, lent_more = capped(big(l for l in pol.get("loans") or [] if l["lender"] == name), config.BRIEFING_MAX_DEBTS)
    for l in owe:
        L.append("  You owe {} {:.0f} (#{}; {:.0%} a turn{}).".format(
            _who(l["lender"]), l["balance"], l["id"], l["rate"],
            "" if l["due"] is None else ("; OVERDUE since turn {}".format(l["due"]) if turn > l["due"] else "; due turn {}".format(l["due"]))))
    L += more_line(owe_more, "debts you owe (smaller)")
    for l in lent:
        L.append("  {} owes you {:.0f} (#{}; {:.0%} a turn{}).".format(
            l["borrower"], l["balance"], l["id"], l["rate"],
            "" if l["due"] is None else ("; OVERDUE since turn {}: you may DEMAND it".format(l["due"]) if turn > l["due"] else "; due turn {}".format(l["due"]))))
    L += more_line(lent_more, "debts owed to you (smaller)")
    dock = pol.get("docket") or []
    cases, cases_more = capped([(i, it) for i, it in enumerate(dock) if it["kind"] == "case" and name in (it["house"], it["against"])],
                               config.BRIEFING_MAX_CASES)
    for i, it in cases:
        what = ("{} demands {:.0f} of {}".format(it["house"], it["amount"], it["against"]) if it.get("case_kind", "debt") == "debt"
                else "{} has denounced {} for contraband".format(it["house"], it["against"]))
        L.append("  Case: {} (filed turn {}); {} before the Governor this turn.".format(
            what, it["filed"], "it is" if i < int(pol.get("hear", 2)) else "it waits ({} ahead of it)".format(i)))
    L += more_line(cases_more, "cases that name you, further down the docket")
    landed, landed_more = capped(list(reversed((pol.get("_mine") or {}).get(name, []))), config.BRIEFING_MAX_RECORDS)
    for r in landed:
        L.append("  You landed {:.0f} {} off the books on turn {} (cost {:.0f}); {}.".format(
            r["qty"], r["good"], r["turn"], r["cost"], "not discovered" if r["status"] == "hidden" else "FOUND by the Crown"))
    L += more_line(landed_more, "earlier landings off the books")
    gave = [g for g in pol.get("gifts") or [] if g["from"] == name]
    got = [g for g in pol.get("gifts") or [] if g["to"] == name]
    if gave:
        L.append("  Gifts you gave (12 turns): " + "; ".join("{} {:.0f} (turn {})".format(g["to"], g["amount"], g["turn"]) for g in gave[-4:]) + ".")
    if got:
        L.append("  Gifts you received (12 turns): " + "; ".join("{} {:.0f} (turn {})".format(g["from"], g["amount"], g["turn"]) for g in got[-4:]) + ".")
    grants, grants_more = capped(list(reversed([g for g in pol.get("grants") or [] if g["house"] == name])), config.BRIEFING_MAX_RECORDS)
    for g in grants:
        L.append("  Turn {}: the Governor {} your {}.".format(g["turn"], "REVOKED" if g["revoked"] else "granted", _what(g["what"])))
    L += more_line(grants_more, "earlier grants and revocations")
    held = (pol.get("impounded") or {}).get(name)
    if held:
        L.append("  The Crown holds goods taken from you: " + names(["{} {:.0f}".format(g, q) for g, q in sorted(held.items(), key=lambda kv: -kv[1])],
                                                                    config.BRIEFING_MAX_RECORDS) + " (a PARDON returns them).")
    return (["Debts, favours and the Governor's court (only what concerns you; interest is a share a turn of the principal still owed):"]
            + L) if L else []


def governor_lines(pol: dict, turn: int) -> List[str]:
    """The Governor's docket: what he takes up this turn, who has been generous to him, what he holds.
    The names and the houses whose goods he holds are capped (config.BRIEFING_MAX_*)."""
    from c1600.sim.glossary import names
    pol = pol or {}
    hear = int(pol.get("hear", 2))
    dock = pol.get("docket") or []
    L = ["Before you this turn (you take up {} a turn; the rest wait):".format(hear)]
    for it in dock[:hear]:
        if it["kind"] == "case" and it.get("case_kind", "debt") == "denounce":
            L.append("  Case #{}: {} denounces {} for contraband (filed turn {}). INQUIRE {{\"house\":\"{}\"}} sends your officers: if they find it, the goods are taken and a fine laid; if not, the accuser pays. DISMISS {{\"house\":\"{}\"}} lets it lie.".format(
                it["id"], it["house"], it["against"], it["filed"], it["against"], it["house"]))
        elif it["kind"] == "case":
            L.append("  Case #{}: {} demands {:.0f} owed by {}, overdue (filed turn {}). SEIZE {{\"house\":\"{}\",\"amount\":<pesos>}} pays the creditor; DISMISS {{\"house\":\"{}\"}} lets it lie.".format(
                it["id"], it["house"], it["amount"], it["against"], it["filed"], it["against"], it["house"]))
        else:
            L.append("  Petition of {}: {} (filed turn {}).".format(it["house"], it["text"], it["filed"]))
    if not dock:
        L.append("  nothing")
    elif len(dock) > hear:
        L.append("  Waiting: {} more ({}).".format(len(dock) - hear, names(sorted({it["house"] for it in dock[hear:]}), config.BRIEFING_MAX_NAMES)))
    mine = {}
    for g in pol.get("gifts") or []:
        if g["to"] == GOVERNOR:
            mine[g["from"]] = mine.get(g["from"], 0.0) + g["amount"]
    if mine:
        L.append("Gifts you received (12 turns): " + names(["{} {:.0f}".format(h, v) for h, v in sorted(mine.items(), key=lambda kv: -kv[1])],
                                                           config.BRIEFING_MAX_NAMES, "; ") + ".")
    if pol.get("impounded"):
        held = sorted(pol["impounded"].items(), key=lambda kv: (-sum(kv[1].values()), kv[0]))
        L.append("Goods you hold for the Crown: " + names(["{}: {}".format(h, names(["{} {:.0f}".format(g, q) for g, q in sorted(v.items(), key=lambda kv: -kv[1])],
                                                                                   config.BRIEFING_MAX_RECORDS)) for h, v in held],
                                                          config.BRIEFING_MAX_RECORDS, "; ") + ".")
    return L


def relation_counts(e: dict) -> Optional[Tuple[str, str, str, str]]:
    """(actor, other, count key, Spanish note) for the pair ledger, or None."""
    k = e.get("kind")
    if k == "gift":
        return e["frm"], e["to"], "gave_gift", "regaló {:.0f} pesos".format(e["amount"])
    if k == "lent" and e.get("loan_kind") == "offer":
        return e["lender"], e["borrower"], "lent", "prestó {:.0f} al {:.0%}".format(e["amount"], e["rate"])
    if k == "lent":
        return e["lender"], e["borrower"], "lent", "prestó {:.0f} (crédito de la plaza)".format(e["amount"])
    if k == "paid_off" and e["lender"] != CROWN:
        return e["borrower"], e["lender"], "repaid", "saldó su deuda #{}".format(e["id"])
    if k == "written_off" and e["lender"] != CROWN:
        return e["borrower"], e["lender"], "defaulted", "quebró debiendo {:.0f}".format(e["amount"])
    if k == "forgiven":
        return e["lender"], e["borrower"], "forgave", "perdonó {:.0f}".format(e["amount"])
    if k == "demanded":
        return e["by"], e["against"], "demanded", "reclamó {:.0f} ante el Gobernador".format(e["amount"])
    if k == "denounced":
        return e["by"], e["against"], "denounced", "lo denunció por contrabando"
    if k == "false_accusation":
        return e["by"], e["against"], "accused_falsely", "lo denunció en falso"
    return None


def chronicle_lines(events: Optional[List[dict]]) -> List[str]:
    """Public acts only: loans, defaults, demands, the Governor's rulings. Gifts are private and are not told."""
    out: List[str] = []
    for e in events or []:
        k = e.get("kind")
        if k == "lent" and e.get("loan_kind") == "offer":
            out.append("{} presta {:.0f} pesos a {} al {:.0%} por vuelta.".format(e["lender"], e["amount"], e["borrower"], e["rate"]))
        elif k == "written_off":
            out.append("{} quiebra y {} pierde {:.0f} pesos de lo que le prestó.".format(e["borrower"], _es(e["lender"]), e["amount"]))
        elif k == "demanded":
            out.append("{} reclama ante el Gobernador los {:.0f} pesos que le debe {}.".format(e["by"], e["amount"], e["against"]))
        elif k == "case_dismissed":
            out.append("El Gobernador deja estar la demanda de {} contra {}.".format(e["by"], e["against"]))
        elif k == "denounced":
            out.append("{} denuncia a {} ante el Gobernador por contrabando.".format(e["by"], e["against"]))
        elif k == "caught":
            out.append("Los oficiales reales sorprenden un desembarco de contrabando de {}: {:.0f} de {} decomisados.".format(e["house"], e["qty"], e["good"]))
        elif k == "convicted":
            out.append("La pesquisa del Gobernador halla contrabando en los almacenes de {}{}.".format(e["house"], " (denunciado por {})".format(e["by"]) if e.get("by") else ""))
        elif k == "false_accusation":
            out.append("La pesquisa no halla nada contra {}; {} paga la multa por denuncia falsa.".format(e["against"], e["by"]))
        elif k == "seized" and e.get("to") == CROWN:
            from c1600.sim.chronicle import _g                # the goods by their names, not their ids (here: chronicle imports this module)
            what = ", ".join("{:.0f} de {}".format(q, _g(g)) for g, q in (e.get("goods") or {}).items())
            out.append("Por orden del Gobernador se embarga a {}{}{}.".format(
                e["house"], " {:.0f} pesos".format(e["cash"]) if e.get("cash") else "", (" y " if e.get("cash") else " ") + what if what else ""))
        elif k == "seized":
            out.append("Por orden del Gobernador se embarga a {} para pagar a {} ({:.0f} pesos en caja y géneros).".format(e["house"], e["to"], e.get("value", 0)))
        elif k == "fined":
            out.append("El Gobernador multa a {} con {:.0f} pesos.".format(e["borrower"], e["amount"]))
        elif k == "pardoned":
            out.append("El Gobernador perdona a {} lo que debía a la Real Hacienda.".format(e["borrower"]))
        elif k == "granted":
            out.append("El Gobernador concede a {} {}.".format(e["house"], LICENCE_ES.get(e["what"], e["what"])))
        elif k == "revoked":
            what = str(e["what"])
            out.append("El Gobernador retira a {} su {}, que pasa a la Real Hacienda.".format(e["house"], what[len(BUILDING):])
                       if what.startswith(BUILDING) else
                       "El Gobernador retira a {} su {}.".format(e["house"], LICENCE_ES.get(what, what)))
    return out


def _es(n: str) -> str:
    return "la Real Hacienda" if n == CROWN else n
