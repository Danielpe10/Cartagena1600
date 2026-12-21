"""
c1600/systems/abasto.py -- the obligado del abasto: the Cabildo auctions, for a term, the first right and the
duty to supply the town with a staple, at no more than the price bid (docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §4;
docs/archive/ECONOMY_REVIEW_2026-12-09.md §8b; ruling E44: meat first, the machinery for any staple).

One row of config.ABASTO_GOODS per staple. For each:
- An auction is cried (the pregón) ABASTO_CRY_TURNS before the contract in force ends, or, with none, every
  ABASTO_CRY_TURNS turns from ABASTO_FIRST_CRY. Houses that make the good bid (BID <good> <price>, through the
  same gates as every order), between the row's floor and ceiling (times its usual price). A second bid only lower.
- When the auction closes the lowest bid wins (the first given, between equal bids): the obligado holds the
  contract for ABASTO_TERM turns. No bid: no contract, and the plaza is free until the next pregón.
- Under contract, in the market (prepare, offers): the obligado asks no more than his price (a cap: pinned to it
  he sold dearer than he would have, and the town went short), and the town buys his first among equal prices;
  a rival cheaper than his cap sells first, and what it sells is off his duty. (In 1600 he is the only maker
  of meat, so this changes little; it matters once there are rivals.)
- After the market (settle): he owes the duty, the row's share of the town's usual demand for the good, scaled
  by its buyers (the fleet's people too), or what the town wanted if less, on a running balance: a shortfall
  may be made up the next turn; more than one turn's duty behind is a short turn, fined on the excess (the units
  short times his price times the row's fine), to the Governor's treasury (the money stays in the city, as a
  guild's fine does). ABASTO_STRIKES short turns in a term forfeit the contract and bar him from that staple's
  auctions for ABASTO_BAR_TURNS turns; the pregón is cried again at once.
- Two prices for a staple of the seasons (ruling E60, water): a row with `dry` holds the obligado to his bid in
  the rains and to his bid times `dry` in the city's dry season (config.WATER_DRY_SEASONS); the bid, the
  auction's bounds and the briefing's numbers are the rains price. With one price for the year the holder of
  water sold his cistern dry by the second season at the rains' price, and water never grew dear enough for
  the cisterns to be enlarged, so the town went shorter in a dry year (probe, 2026-12-18). A row without
  `dry` (meat) has one price.

State and rules only. Orders reach it through agent_actions (BID), and the rule-driven makers' bids are given
there too (agent_actions.abasto_turn), so every house passes the same gates. A rule maker bids only if it has
lately sold the town the duty (supplied_by) and the plaza's price is under the ceiling: without those gates the
lone butcher took contracts he could not fill, and the fines took the gold for his livestock (six seeds,
2026-12-17). With them the rule city's meat supply and price are level with the free plaza's.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional, Tuple

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES


def table(sim: Any = None) -> Dict[str, dict]:
    """The staples under an abasto in this world: config.ABASTO_GOODS, of this era's goods, each row whose
    "switch" (a name in config) is on."""
    if not getattr(config, "ABASTO_ON", False):
        return {}
    allowed = getattr(sim, "goods_allowed", None) if sim is not None else None
    return {g: r for g, r in config.ABASTO_GOODS.items() if g in BASE_PRICES and (allowed is None or g in allowed)
            and (getattr(config, r["switch"]) if r.get("switch") else True)}   # a misspelt switch fails, never turns a row off


def word(text: Any) -> Optional[str]:
    """The staple a word names in a BID (carne, meat, cured_meat ...), or None."""
    t = str(text or "").lower().strip()
    for g, r in getattr(config, "ABASTO_GOODS", {}).items():
        if t == g or t in r.get("words", ()):
            return g
    return None


def bounds(good: str) -> Tuple[float, float]:
    """(floor, ceiling) of a bid for this staple, in pesos a unit."""
    r, base = config.ABASTO_GOODS[good], BASE_PRICES[good]
    return round(base * float(r["floor"]), 2), round(base * float(r["ceiling"]), 2)


def duty(sim: Any, good: str) -> float:
    """Units a turn the obligado owes the town: the row's share of the usual demand, by the town's buyers."""
    town = getattr(sim, "town", None)
    buyers = float(getattr(town, "consumer_population", getattr(town, "population", config.DEMAND_SCALE_POP)))
    usual = float(getattr(config, "BASE_{}_DEMAND".format(good.upper()), 0.0))
    return round(float(config.ABASTO_GOODS[good]["duty"]) * usual * buyers / max(1.0, float(config.DEMAND_SCALE_POP)), 2)


def dry_mult(good: str) -> float:
    """The row's dry-season multiple of the contract price (E60); 1.0 for a staple with one price."""
    return float(config.ABASTO_GOODS.get(good, {}).get("dry", 1.0))


def in_dry_season(turn: int) -> bool:
    from c1600.sim.events import season_of
    return season_of(turn) in tuple(config.WATER_DRY_SEASONS)


def year_mult(good: str) -> float:
    """The contract price's mean multiple over a year: what a bid in the rains comes to, a turn, on average."""
    from c1600.sim.events import season_of
    n = max(1, int(config.TURNS_PER_YEAR))
    dry = sum(1 for t in range(1, n + 1) if season_of(t) in tuple(config.WATER_DRY_SEASONS))
    return (dry * dry_mult(good) + (n - dry)) / n


def price_now(good: str, c: dict, turn: int) -> float:
    """The most the obligado may ask for his staple this turn: his price, times the row's `dry` in the dry
    season (E60)."""
    m = dry_mult(good)
    return round(float(c["price"]) * (m if m != 1.0 and in_dry_season(turn) else 1.0), 2)


class AbastoBook:
    def __init__(self) -> None:
        self.contracts: Dict[str, dict] = {}     # good -> {holder, price, since, until, short_turns, fines, last}
        self.auctions: Dict[str, dict] = {}      # good -> {opened, closes, floor, ceiling, bids: {house: {price, turn, seq}}}
        self.barred: Dict[str, int] = {}         # "good|house" -> the first turn it may bid for that staple again
        self.next_cry: Dict[str, int] = {}       # good -> the earliest turn of its next pregón, with no contract
        self.seq = 0
        self.supplied: Dict[str, Dict[str, float]] = {}   # good -> house -> units a turn it sold the town, smoothed

    # ------------------------------------------------------------------ queries
    def supplied_by(self, good: str, house: str) -> float:
        """Units a turn this house has lately sold the town of this staple (smoothed; 0 if never)."""
        return float(getattr(self, "supplied", {}).get(good, {}).get(house, 0.0))

    def holder(self, good: str) -> Optional[str]:
        c = self.contracts.get(good)
        return c["holder"] if c else None

    def lowest_bid(self, good: str) -> Optional[Tuple[str, dict]]:
        a = self.auctions.get(good)
        if not a or not a["bids"]:
            return None
        return min(a["bids"].items(), key=lambda kv: (kv[1]["price"], kv[1]["seq"]))

    def barred_for(self, good: str, name: str, turn: int) -> Optional[str]:
        until = self.barred.get("{}|{}".format(good, name))
        if until is not None and int(turn) < until:
            return "faltó al abasto de {}: no puede pujar hasta la vuelta {}".format(_es(good), until)
        return None

    # ------------------------------------------------------------------ the bid (gates)
    def bid(self, sim: Any, agent: Any, name: str, act: dict, turn: int, dry: bool, makes: bool) -> Tuple[bool, str]:
        """BID <good> <price> through the gates; on refusal act["_gate"] names the gate."""
        good, price = act["obra"], float(act["price"])
        label = _es(good)
        a = self.auctions.get(good)
        if a is None:
            act["_gate"] = "legality"
            return False, "no se remata ahora el abasto de {}".format(label)
        if not makes:
            act["_gate"] = "standing"
            return False, "sólo quien hace {} puede pujar por su abasto".format(label)
        if price > a["ceiling"] + 1e-6:
            act["_gate"] = "legality"
            return False, "la puja ({:.2f}) pasa de la postura máxima del Cabildo, {:.2f}".format(price, a["ceiling"])
        if price < a["floor"] - 1e-6:
            act["_gate"] = "legality"
            return False, "puja temeraria: por menos de {:.2f} no hay abasto de {}".format(a["floor"], label)
        why = self.barred_for(good, name, turn)
        if why is not None:
            act["_gate"] = "standing"
            return False, why
        mine = a["bids"].get(name)
        if mine is not None and price >= mine["price"] - 1e-6:
            act["_gate"] = "rate"
            return False, "ya pujó {:.2f}: sólo puede bajar su puja".format(mine["price"])
        low = self.lowest_bid(good)
        if not dry:
            self.seq += 1
            a["bids"][name] = {"price": round(price, 2), "turn": int(turn), "seq": self.seq}
        return True, "puja {:.2f} por el abasto de {} (postura máxima {:.2f}; {}; se remata la vuelta {}; deberá dar unas {:.0f} por vuelta)".format(
            price, label, a["ceiling"], "la más baja hasta ahora {:.2f}".format(low[1]["price"]) if low else "primera puja",
            a["closes"], duty(sim, good))

    # ------------------------------------------------------------------ each turn, before the market
    def step(self, sim: Any, turn: int, events: List[dict]) -> None:
        if not table(sim):                           # the abasto switched off (or no staple of this era): none runs
            self.contracts.clear()
            self.auctions.clear()
            return
        live = {a.name for a in (getattr(sim, "agents", None) or []) if not getattr(a, "bankrupt", False)}
        for good in table(sim):
            c = self.contracts.get(good)
            if c is not None and (turn >= c["until"] or c["holder"] not in live):
                self.contracts.pop(good)
                events.append(_event("ABASTO_ENDED", good, c["holder"],
                                     "Acaba el abasto de {} de {}{}.".format(_es(good), c["holder"],
                                                                         "" if c["holder"] in live else ": la casa quebró")))
            a = self.auctions.get(good)
            if a is not None and turn >= a["closes"]:
                self._close(good, turn, live, events)
            if good not in self.auctions and self._due(good, turn):
                self._cry(sim, good, turn, events)

    def _due(self, good: str, turn: int) -> bool:
        c = self.contracts.get(good)
        if c is not None:
            return c["until"] - turn <= int(config.ABASTO_CRY_TURNS)
        return turn >= max(int(config.ABASTO_FIRST_CRY), self.next_cry.get(good, 0))

    def _cry(self, sim: Any, good: str, turn: int, events: List[dict]) -> None:
        c = self.contracts.get(good)
        floor, ceiling = bounds(good)
        closes = c["until"] if c is not None else turn + int(config.ABASTO_CRY_TURNS)
        self.auctions[good] = {"opened": int(turn), "closes": int(closes), "floor": floor, "ceiling": ceiling, "bids": {}}
        events.append(_event("ABASTO_CRIED", good, None,
                             "Pregón: el Cabildo saca a remate el abasto de {} por {} vueltas, con postura máxima de {:.2f}; "
                             "el obligado dará unas {:.0f} por vuelta; se remata la vuelta {}.".format(
                                 _es(good), int(config.ABASTO_TERM), ceiling, duty(sim, good), closes)))

    def _close(self, good: str, turn: int, live: set, events: List[dict]) -> None:
        a = self.auctions.pop(good)
        bids = sorted(((n, b) for n, b in a["bids"].items() if n in live and self.barred_for(good, n, turn) is None),
                      key=lambda kv: (kv[1]["price"], kv[1]["seq"]))
        label = _es(good)
        if not bids:
            self.next_cry[good] = turn + int(config.ABASTO_CRY_TURNS)
            events.append(_event("ABASTO_DESERTED", good, None,
                                 "Nadie puja por el abasto de {}: la plaza queda libre.".format(label)))
            return
        name, b = bids[0]
        self.contracts[good] = {"holder": name, "price": b["price"], "since": int(turn), "until": int(turn) + int(config.ABASTO_TERM),
                                "short_turns": 0, "fines": 0.0, "behind": 0.0, "last": None}
        dry = dry_mult(good)
        if dry != 1.0:                               # two prices (E60): the dry season's, for the log and the briefing
            self.contracts[good]["dry_price"] = round(b["price"] * dry, 2)
        events.append(_event("ABASTO_AWARDED", good, name,
                             "Se remata el abasto de {} en {} a {:.2f}{} por {} vueltas ({} puja{}).".format(
                                 label, name, b["price"],
                                 " ({:.2f} en la seca)".format(b["price"] * dry) if dry != 1.0 else "",
                                 int(config.ABASTO_TERM), len(bids), "" if len(bids) == 1 else "s"))
                      | {"price": b["price"], "bids": len(bids)})

    # ------------------------------------------------------------------ the market
    def prepare(self, sell_orders: list, agent_by_id: Dict[Any, Any], free: Any = (), turn: int = 0) -> None:
        """Before clearing: the obligado asks no more than his contract price for his staple (the postura is a
        cap: pinned to it, he sold dearer than he would have asked and the town went short, 2026-12-17 probe).
        `free`: (house, good) pairs that ask over their cap this turn (OVERCHARGE; fiel.py, E54): not held to it.
        `turn`: for the dry season's price of a staple with two (E60)."""
        self._ahead = {}                             # this turn's offers ranked ahead of his (offers, settle)
        for o in sell_orders:
            c = self.contracts.get(o.resource)
            if c is not None and not getattr(o, "is_import", False) \
                    and getattr(agent_by_id.get(o.agent_id), "name", None) == c["holder"] \
                    and (c["holder"], o.resource) not in free:
                o.ask_price = min(float(o.ask_price), price_now(o.resource, c, turn))

    def offers(self, resource: str, offers: list, agent_by_id: Dict[Any, Any], key=None) -> list:
        """The offers of a staple in the order the town buys them: by price (`key`, the market's), and the
        obligado's first among equal prices. Put first even when dearer, he sold the town dear while a cheaper
        rival sold nothing, and the market's clearing, which stops at the first offer too dear, cut the cheaper
        ones off (QA 2026-12-17, F3/F4). A rival cheaper than his cap sells first; his duty is then less."""
        c = self.contracts.get(resource)
        if c is None:
            return offers
        mine = lambda o: not getattr(o, "is_import", False) and getattr(agent_by_id.get(o.agent_id), "name", None) == c["holder"]
        key = key or (lambda o: float(o.ask_price))
        ranked = sorted(offers, key=lambda o: (round(float(key(o)), 6), 0 if mine(o) else 1))
        # What the town could buy ahead of his first offer: only that is off his duty (settle). With no offer of
        # his, nothing is ahead of him; the city's reserve is never in this list (it sells after every offer).
        ahead: Dict[str, float] = {}
        if any(mine(o) for o in ranked):
            for o in ranked:
                if mine(o):
                    break
                n = "IMPORT" if getattr(o, "is_import", False) else getattr(agent_by_id.get(o.agent_id), "name", None)
                ahead[n] = ahead.get(n, 0.0) + float(o.quantity)
        book = getattr(self, "_ahead", None)
        if book is None:
            book = self._ahead = {}
        prev = book.setdefault(resource, {})
        for n, q in ahead.items():                   # a second pass over the same offers: the larger reading
            prev[n] = max(prev.get(n, 0.0), q)
        return ranked

    # ------------------------------------------------------------------ each turn, after the market
    def settle(self, sim: Any, trades: list, unmet: Dict[str, float], turn: int, turn_log: dict) -> None:
        """The duty: what the obligado sold the town against what he owed; a short turn is fined. Writes the
        book into the turn's log."""
        if not table(sim) and not self.contracts:   # switched off: nothing written, as before the abasto
            return
        events = turn_log.setdefault("events", [])
        if not hasattr(self, "supplied"):            # a book saved before the record of supply
            self.supplied = {}
        a = float(config.ABASTO_SUPPLY_SMOOTH)
        for good in table(sim):                      # what each house sells the town, for the next pregón's bidders
            sold_by: Dict[str, float] = {}
            for tr in trades:
                if tr.resource == good and tr.buyer == "TOWN":
                    sold_by[tr.seller] = sold_by.get(tr.seller, 0.0) + float(tr.quantity)
            rec = self.supplied.setdefault(good, {})
            for house in set(rec) | set(sold_by):
                rec[house] = round((1.0 - a) * rec.get(house, sold_by.get(house, 0.0)) + a * sold_by.get(house, 0.0), 3)
        for good, c in list(self.contracts.items()):
            to_town = [tr for tr in trades if tr.resource == good and tr.buyer == "TOWN"]
            sold = sum(tr.quantity for tr in to_town if tr.seller == c["holder"])
            # What the town bought from offers ranked ahead of his (E48) is off his duty; not what filled his gap
            # after he ran out, nor the city's reserve (QA 2026-12-17, R1).
            ahead = (getattr(self, "_ahead", None) or {}).get(good, {})
            cheaper = sum(min(ahead[n], sum(tr.quantity for tr in to_town if tr.seller == n)) for n in ahead)
            wanted = sum(tr.quantity for tr in to_town) + float(unmet.get(good, 0.0)) - cheaper
            due = min(duty(sim, good), wanted)
            # A running balance: a turn's shortfall may be made up the next (a butcher kills in batches); more
            # sold than owed pays the balance down, never below nothing. Only more than one turn's duty behind is
            # a short turn: fined on the excess, which is then written off.
            behind = max(0.0, float(c.get("behind", 0.0)) + due - sold)
            short = max(0.0, behind - due)
            c["behind"] = round(min(behind, due), 2)
            fine = 0.0
            if short >= 0.5:                           # half a unit: what rounding and batches leave, not a short turn
                house = next((a for a in sim.agents if a.name == c["holder"]), None)
                fine = round(min(max(0.0, float(getattr(house, "gold", 0.0))),
                                 short * price_now(good, c, turn) * float(config.ABASTO_GOODS[good]["fine"])), 2)
                if house is not None and fine > 0:
                    house.gold -= fine
                    sim.governor.treasury += fine          # stays inside the city: no outside flow
                c["short_turns"] += 1
                c["fines"] = round(c["fines"] + fine, 2)
                events.append(_event("ABASTO_SHORT", good, c["holder"],
                                     "{} faltó al abasto de {}: va {:.1f} por detrás de más de una vuelta (esta vuelta dio {:.1f} de {:.1f}); multa de {:.0f} pesos ({} de {} faltas).".format(
                                         c["holder"], _es(good), short, sold, due, fine, c["short_turns"], int(config.ABASTO_STRIKES)))
                              | {"short": round(short, 2), "fine": fine})
            c["last"] = {"turn": int(turn), "due": round(due, 2), "sold": round(sold, 2), "behind": c["behind"],
                         "short": round(short, 2), "fine": fine}
            if c["short_turns"] >= int(config.ABASTO_STRIKES):
                self.contracts.pop(good)
                self.barred["{}|{}".format(good, c["holder"])] = int(turn) + int(config.ABASTO_BAR_TURNS)
                self.next_cry[good] = int(turn) + 1
                self.auctions.pop(good, None)
                events.append(_event("ABASTO_FORFEITED", good, c["holder"],
                                     "El Cabildo quita el abasto de {} a {} por {} faltas; se pregona de nuevo.".format(
                                         _es(good), c["holder"], c["short_turns"])))
        turn_log["abasto"] = self.snapshot()

    def snapshot(self) -> dict:
        return {"contracts": {g: dict(c, last=dict(c["last"]) if c.get("last") else None) for g, c in self.contracts.items()},
                "auctions": {g: {"closes": a["closes"], "floor": a["floor"], "ceiling": a["ceiling"], "bids": len(a["bids"]),
                                 "lowest": (self.lowest_bid(g) or (None, {"price": None}))[1]["price"]}
                             for g, a in self.auctions.items()}}


def _es(good: str) -> str:
    """The staple's name in the town's chronicle."""
    return str(config.ABASTO_GOODS.get(good, {}).get("name") or good.replace("_", " "))


def _event(name: str, good: str, house: Optional[str], text: str) -> dict:
    return {"name": name, "kind": name.lower(), "good": good, "house": house, "description": text}


def book(sim: Any) -> AbastoBook:
    """The world's book (a world saved before the abasto gets one)."""
    if getattr(sim, "abasto", None) is None:
        sim.abasto = AbastoBook()
    return sim.abasto


# --------------------------------------------------------------------------- the briefing
def bid_lines(sim: Any, name: str, makes) -> List[Tuple[str, str]]:
    """(example order, note) for each staple cried now that the house makes and may bid for."""
    b, turn, out = getattr(sim, "abasto", None), getattr(sim, "turn", 0), []
    if b is None:
        return out
    for good, a in sorted(b.auctions.items()):
        if not makes(good) or b.barred_for(good, name, turn) is not None:
            continue
        low, mine = b.lowest_bid(good), a["bids"].get(name)
        price = min(a["ceiling"], (low[1]["price"] - 0.05) if low and low[0] != name else a["ceiling"])
        if price < a["floor"] or (mine is not None and price >= mine["price"]):
            continue
        out.append(('{{"verb":"BID","obra":"{}","price":{:.2f}}}'.format(good, price),
                    # Trimmed 2026-12-18 (QA loose-ends, F1): a house holding both rows while they are cried again
                    # carries two of these and two contract lines, the briefing's worst case.
                    "abasto of {}, {} turns: yours sold first at equal prices, at no more than your bid{}; owe ~{:.0f} a turn "
                    "or a fine; bids {:.2f}-{:.2f}, {}; closes turn {}".format(
                        good, int(config.ABASTO_TERM), " ({:g}x in the dry season)".format(dry_mult(good)) if dry_mult(good) != 1.0 else "",
                        duty(sim, good), a["floor"], a["ceiling"],
                        "lowest {:.2f}{}".format(low[1]["price"], " (yours)" if low[0] == name else "") if low else "no bid yet",
                        a["closes"])))
    return out


def contract_lines(sim: Any, name: str) -> List[str]:
    """What a house's briefing says of the abasto contracts it holds."""
    b = getattr(sim, "abasto", None)
    if b is None:
        return []
    out = []
    for good, c in sorted(b.contracts.items()):
        if c["holder"] != name:
            continue
        last = c.get("last") or {}
        out.append("  Your abasto of {} to turn {}: sold first at equal prices, at no more than {:.2f}{}; owe ~{:.0f} a turn; "
                   "{} short of {} ({:.0f} in fines){}.".format(
                       good, c["until"], c["price"], " ({:.2f} in the dry season)".format(c["dry_price"]) if c.get("dry_price") else "",
                       duty(sim, good), c["short_turns"], int(config.ABASTO_STRIKES), c["fines"],
                       "; last turn gave {:.0f} of {:.0f}".format(last["sold"], last["due"]) if last else ""))
    return out
