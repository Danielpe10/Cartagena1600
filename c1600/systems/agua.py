"""
c1600/systems/agua.py -- the city's water: the year's rain, the cisterns and the water-carriers
(docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §3; ruling E43: water is a good, not a gauge).

Cartagena has no river and no spring on the island: its water is the rain caught in cisterns (aljibes),
and what water-carriers (aguadores) bring from the mainland. The dry season is seasons 1-2
(January to June by the turns' calendar, E13; WATER_DRY_SEASONS), the rains seasons 3-4. Cartagena's real
dry months, December to April, fall mostly in the first.
- **The year's rain** is one roll a year for the whole city, at the first season of the rains
  (WATER_RAIN_ROLL_SEASON): a dry year fills every cistern less. It is drawn from the world's own
  random stream, only while WATER_ON.
- **The cisterns** (c1600/buildings/aljibe.py) are told the season and the year's rain each turn before
  the houses decide (`step`), fill with the rains and are sold by their owners.
- **The water-carriers** offer water each turn at AGUADOR_PRICE_MULT of its usual price, up to
  AGUADOR_SHARE of the town's usual demand (by its buyers, the fleet's people too); in the dry season the
  mainland runs low too, and they bring AGUADOR_DRY_SHARE at AGUADOR_DRY_PRICE_MULT (E76). They are poor men:
  what the town pays them goes to the poor stratum (ledger.household), so no peso leaves the city.
  They sell after cheaper cistern water, by the market's own order. A tasa under their price keeps them
  away: a cap without supply makes a shortage (plan §3).
- Each turn the book writes the cisterns, the year's rain and the carriers' sales into turn_log["agua"],
  and every house's briefing has one line of it (`briefing_line`).

- **The ships' water** (aguada, E61): on its last turn in port the fleet takes water for the run to Havana
  (AGUADA_WEEKS), after the town has bought: what the market left, cheapest first at each seller's ask, the
  cisterns and the carriers alike, paid with money from abroad (`aguada`). Bought before what is above a
  cistern's size runs off, so the rains' glut can go to the ships. Not the town's water: the abasto's duty
  counts only what the town bought (abasto.settle).
Water is the abasto's second row (abasto.py, E60).
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config, ledger
from c1600.sim.resources import BASE_PRICES

GOOD = "water"
FLEET = "FLOTA"                                  # the buyer's name on the fleet's trades (aguada)
CARRIERS = "AGUADORES"           # the seller's name in the trade log


def on(sim: Any = None) -> bool:
    """Water is in this world: the switch is on and the good belongs to its era."""
    if not getattr(config, "WATER_ON", False):
        return False
    allowed = getattr(sim, "goods_allowed", None) if sim is not None else None
    return allowed is None or GOOD in allowed


def season_of(turn: int) -> int:
    from c1600.sim.events import season_of as _s
    return _s(turn)


def good_on(good: str) -> bool:
    """False only for water while WATER_ON is off: a gate (FOUND, the player's BUILD) refuses a cistern then
    (QA 2026-12-17, F3)."""
    return good != GOOD or bool(getattr(config, "WATER_ON", False))


# --------------------------------------------------------------------------- the cistern's rules, in one place
# Daniel's rulings E50 and E51. Every path that builds, prices, rebuilds, stores or sells a cistern or its water
# asks these, never the good's name or the building's class on its own (QA 2026-12-17, round 3: each round found
# another path around a rule written at one site).
def is_cistern(b: Any) -> bool:
    from c1600.buildings.aljibe import Aljibe
    return isinstance(b, Aljibe)


def material(good: str, named: Optional[str] = None) -> str:
    """What a new building that makes `good` (a good or a chain's name) is built in: a cistern in stone whatever
    its builder names (E50); anything else in what is named, else BUILD_NEW_MATERIAL. FOUND, its offer in the
    briefing, the rule's founding, the player's BUILD and the Construir page's price all ask this."""
    if good == GOOD:
        return config.ALJIBE_MATERIAL
    return named or config.BUILD_NEW_MATERIAL


def materials_for(b: Any) -> tuple:
    """The materials a standing building may be rebuilt in: a cistern only in stone (E51)."""
    from c1600.systems import obras
    return (config.ALJIBE_MATERIAL,) if is_cistern(b) else tuple(obras.MATERIALS)


def rebuild_material(b: Any, named: str) -> str:
    """A REBUILD of `b` in `named`: a cistern is rebuilt in stone whatever is named (E51), as FOUND does."""
    return config.ALJIBE_MATERIAL if is_cistern(b) else named


def taxed(good: str) -> bool:
    """Whether a sale of `good` pays the alcabala: water does not, whoever sells it and however (E50)."""
    return good != GOOD


def keeps_its_stock(b: Any) -> bool:
    """A building whose stock never goes to a bodega: a cistern's water leaves it only by sale or run-off (E50)."""
    return is_cistern(b)


def spared_1586(b: Any) -> bool:
    """A cistern comes through the 1586 start sound: a stone tank under a house does not burn, and the raid's
    draws for every other building are then the same as with water off (E51)."""
    return is_cistern(b)


def turns_to_rains(turn: int) -> int:
    """Turns from this one to the first season of the rains (0 in the wet season)."""
    s, year = season_of(turn), max(1, int(config.TURNS_PER_YEAR))
    if s not in tuple(config.WATER_DRY_SEASONS):
        return 0
    return (int(config.WATER_RAIN_ROLL_SEASON) - s) % year


def cisterns(sim: Any) -> List[Any]:
    """Every aljibe of a live house."""
    out = []
    for a in getattr(sim, "agents", None) or []:
        if getattr(a, "bankrupt", False):
            continue
        out.extend(b for b in getattr(a, "buildings", []) or [] if is_cistern(b))
    return out


def is_dry(season: Optional[int]) -> bool:
    return season is not None and int(season) in tuple(config.WATER_DRY_SEASONS)


def carriers_quantity(town: Any, season: Optional[int] = None) -> float:
    """Units a turn the water-carriers can bring: AGUADOR_SHARE of the usual demand (AGUADOR_DRY_SHARE in the
    dry season, E76), by the town's buyers."""
    buyers = float(getattr(town, "consumer_population", getattr(town, "population", config.DEMAND_SCALE_POP)))
    share = config.AGUADOR_DRY_SHARE if is_dry(season) else config.AGUADOR_SHARE
    return round(float(share) * float(config.BASE_WATER_DEMAND) * buyers / max(1.0, float(config.DEMAND_SCALE_POP)), 2)


def carriers_price(season: Optional[int] = None) -> float:
    """The carriers' price: AGUADOR_PRICE_MULT of water's usual price, AGUADOR_DRY_PRICE_MULT in the dry season."""
    mult = config.AGUADOR_DRY_PRICE_MULT if is_dry(season) else config.AGUADOR_PRICE_MULT
    return round(BASE_PRICES[GOOD] * float(mult), 2)


class WaterBook:
    def __init__(self) -> None:
        self.year_rain: float = 1.0          # this year's rain against the usual (1.0)
        self.rain_year: Optional[int] = None  # the turn it was rolled
        self.carried: float = 0.0            # what the carriers sold this turn
        self.carried_paid: float = 0.0
        self.offered: float = 0.0
        self.away: bool = False              # a tasa under their price kept them away this turn
        self.aguada: Optional[dict] = None   # the fleet's water this turn: {wanted, took, paid, from}
        self.season: Optional[int] = None    # this turn's season (step); None before the first step

    # ------------------------------------------------------------------ each turn, before the houses
    def step(self, sim: Any, turn: int) -> None:
        if not on(sim):
            return
        season = season_of(turn)
        self.season = season
        if season == int(config.WATER_RAIN_ROLL_SEASON):
            rng = getattr(sim, "rng", None)
            g = rng.gauss(float(config.WATER_YEAR_RAIN_MEAN), float(config.WATER_YEAR_RAIN_STD)) if rng else 1.0
            self.year_rain = round(min(float(config.WATER_YEAR_RAIN_MAX), max(float(config.WATER_YEAR_RAIN_MIN), g)), 3)
            self.rain_year = int(turn)
        for c in cisterns(sim):
            c.season, c.year_rain = season, self.year_rain
        self.carried = self.carried_paid = self.offered = 0.0
        self.away = False
        self.aguada = None

    # ------------------------------------------------------------------ the market (Market.clear)
    def post_carriers(self, market: Any, town: Any, tasas: Optional[Dict[str, float]]) -> None:
        """The carriers' offer for this turn, after the tasas are applied (a cap under their price keeps
        them away)."""
        allowed = getattr(town, "allowed_goods", None)
        if not getattr(config, "WATER_ON", False) or (allowed is not None and GOOD not in allowed):
            return
        season = getattr(self, "season", None)
        price, qty = carriers_price(season), carriers_quantity(town, season)
        cap = (tasas or {}).get(GOOD)
        if cap is not None and cap < price - 1e-9:
            self.away = True
            return
        if qty <= 0:
            return
        from c1600.systems.market import OrderEntry
        market.sell_orders.append(OrderEntry(agent_id=None, resource=GOOD, quantity=qty, ask_price=price,
                                             is_import=False, paid_to="poor"))
        self.offered = qty

    def carriers_sold(self, qty: float, paid: float) -> None:
        """The market sold `qty` of the carriers' water for `paid` (already credited to the poor)."""
        self.carried = round(self.carried + qty, 2)
        self.carried_paid = round(self.carried_paid + paid, 2)

    # ------------------------------------------------------------------ the record
    def snapshot(self, sim: Any, turn: int) -> dict:
        cs = cisterns(sim)
        held, size = sum(c.stock for c in cs), sum(c.capacity for c in cs)
        return {"season": season_of(turn), "dry": season_of(turn) in tuple(config.WATER_DRY_SEASONS),
                "turns_to_rains": turns_to_rains(turn), "year_rain": self.year_rain,
                "held": round(held, 1), "capacity": round(size, 1),
                "caught": round(sum(c.caught for c in cs), 1), "spilled": round(sum(c.spilled for c in cs), 1),
                "lost": round(sum(getattr(c, "lost", 0.0) for c in cs), 1),
                "carriers": {"offered": self.offered, "sold": self.carried, "paid": self.carried_paid,
                             "price": carriers_price(getattr(self, "season", None)), "away": self.away},
                **({"aguada": dict(self.aguada)} if getattr(self, "aguada", None) else {}),
                "cisterns": {c.owner.name: {"held": round(c.stock, 1), "size": round(c.capacity, 1)} for c in cs
                             if getattr(c, "owner", None) is not None}}


def profit_draw_frac(house: Any) -> float:
    """The share of a house's turn profit its owner household draws (engine, "house profits").

    A house that holds nothing but cisterns has no inputs to buy and little to build: its owner, a convent or a
    notable, lives off the water (ALJIBE_PROFIT_DRAW). Kept in the house, that money left circulation and the
    merchants who sell to the households missed it. Every other house draws AGENT_PROFIT_HIGH_FRAC.
    """
    blds = list(getattr(house, "buildings", None) or [])
    # A player's cistern keeps the usual share: the draw is for the rule city's cistern houses (QA round 2, F15).
    if config.WATER_ON and blds and all(is_cistern(b) and not getattr(b, "is_player_owned", False) for b in blds):
        return max(config.AGENT_PROFIT_HIGH_FRAC, config.ALJIBE_PROFIT_DRAW)
    return config.AGENT_PROFIT_HIGH_FRAC


# The city's cisterns (agua.py; plan step 2, E43). The engine founds them only while config.WATER_ON, after the merchants, so a
# world with water off is the world before it. Convents and some high houses held the town's aljibes (plan §3);
# the names are the builder's (?) (ruling A23): no source names an aljibe's owner in 1600.
ROSTER = [
    # (name, archetype)
    ("Aljibe de Santo Domingo", "Cautious Merchant"),   # (?) the Dominicans' convent, in the city since the 1550s
    ("Aljibe de los Portales",  "Efficient Producer"),  # (?) a high house's cistern by the plaza
]


def found_cisterns(rng: Any, roster: List[tuple]) -> List[Any]:
    """The roster's cistern houses (ROSTER): a house each, of size ALJIBE_ROSTER_SIZE, ALJIBE_START_FULL
    of it held, with FARMER_GOLD_MIN..MAX in hand. The engine founds them at the start; `adopt` founds them in a
    world saved before water."""
    from c1600.buildings.aljibe import make_farm
    from c1600.houses.profile import make_preset
    from c1600.houses.casa import Casa
    from c1600.sim.resources import WATER_CHAIN
    out = []
    for w_name, w_arch in roster:
        casa = Casa(profile=make_preset(w_arch, w_name),
                    starting_gold=rng.uniform(config.FARMER_GOLD_MIN, config.FARMER_GOLD_MAX), licenses={"farm"})
        cistern = make_farm(WATER_CHAIN, int(config.ALJIBE_ROSTER_SIZE), rng=rng)
        casa.add_building(cistern, pay_construction=False)
        casa.inventory[GOOD] = round(cistern.capacity * float(config.ALJIBE_START_FULL), 1)
        out.append(casa)
    return out


def adopt(sim: Any) -> None:
    """A world that has not had water: a save from before water (QA 2026-12-17, F2, round 2), or one that has run
    with the switch off. Its market gets the water row whatever the switch says, since the market loops over every
    good (round 3, R4). On its first turn with water on, once: water among its era's goods, and the cistern houses,
    whose cash comes in from outside the city (ledger CAMPO), so no peso is unexplained.
    Whether that has happened is the world's own flag, `water_founded`, set by the engine when it founds the cisterns
    at the start; not the market's row, which a world run with water off has too (round 4, S2). A world whose
    cistern houses later fail keeps its flag and gets no new ones."""
    market = getattr(sim, "market", None)
    if market is not None and GOOD not in market.price_history:
        market.price_history[GOOD] = []
        market.last_price.setdefault(GOOD, BASE_PRICES[GOOD])
    if not getattr(config, "WATER_ON", False) or getattr(sim, "water_founded", False):
        return
    from c1600.sim.resources import goods_in_era
    era = getattr(sim, "era", None)
    if era is not None and GOOD in goods_in_era(era):
        for allowed in {id(x): x for x in (getattr(sim, "goods_allowed", None),
                                           getattr(getattr(sim, "town", None), "allowed_goods", None))
                        if isinstance(x, set)}.values():
            allowed.add(GOOD)
    sc = config.SCENARIO_CONFIGS.get(getattr(sim, "scenario", None) or "default", config.SCENARIO_CONFIGS["default"])
    agents = getattr(sim, "agents", None) or []
    had = any(is_cistern(b) for a in agents for b in getattr(a, "buildings", None) or [])   # built with water, before the flag
    if on(sim) and not had and sc.get("roster") != "frontier":
        sim._use_counters()
        houses = found_cisterns(sim.rng, ROSTER)
        sim.agents.extend(houses)
        ledger.outside(ledger.CAMPO, sum(h.gold for h in houses), "cisterns founded in an older world")
    sim.water_founded = True


def book(sim: Any) -> WaterBook:
    """The world's book (a world saved before water gets one)."""
    if getattr(sim, "agua", None) is None:
        sim.agua = WaterBook()
    return sim.agua


def turn(sim: Any, t: int) -> None:
    """Before the houses decide: the year's rain and the season reach every cistern; the market learns the book."""
    adopt(sim)
    if not on(sim):
        return
    b = book(sim)
    sim.market.agua = b
    b.step(sim, t)


def aguada_wanted() -> float:
    """The water the fleet takes before it sails: AGUADA_WEEKS of its people's at the town's rate a head (E61)."""
    return round(float(config.AGUADA_WEEKS) * float(config.BASE_WATER_DEMAND) * float(config.FLEET_PEOPLE)
                 / max(1.0, float(config.DEMAND_SCALE_POP)), 2)


def fleet_sails_after(sim: Any) -> bool:
    """This is the fleet's last turn in port: its calendar event ends with this turn (events tick after the market)."""
    from c1600.sim import events as _events
    return any(getattr(ev, "name", None) == _events.TREASURE_FLEET.name and int(getattr(ev, "duration", 0)) <= 1
               for ev in (getattr(sim, "active_events", None) or []))


def aguada(sim: Any, t: int, turn_log: dict) -> float:
    """The fleet's water (E61), on its last turn in port, after the town's market: from the water offers the market
    left, cheapest first at each seller's ask (the caps of the tasa and the abasto already applied), up to
    aguada_wanted(). A house is paid into its gold, the carriers into the poor stratum; the money comes from abroad
    (ledger EXTERIOR). Returns what it took."""
    if not (on(sim) and getattr(config, "AGUADA_ON", False) and fleet_sails_after(sim)):
        return 0.0
    m = getattr(sim, "market", None)
    if m is None:
        return 0.0
    by_id = {getattr(a, "id", None): a for a in (getattr(sim, "agents", None) or [])}
    offers = sorted((o for o in (getattr(m, "unsold", None) or [])
                     if o.resource == GOOD and o.quantity > 1e-9 and not getattr(o, "is_import", False)),
                    key=lambda o: float(o.ask_price))
    want, left, took, paid, sellers = aguada_wanted(), aguada_wanted(), 0.0, 0.0, {}
    records = []
    for o in offers:
        if left <= 1e-9:
            break
        price = m._clamp_price(GOOD, float(o.ask_price))
        paid_to = getattr(o, "paid_to", None)
        seller = None if paid_to else by_id.get(o.agent_id)
        if seller is None and not paid_to:
            continue
        have = float(o.quantity) if paid_to else min(float(o.quantity), float(seller.inventory.get(GOOD, 0.0)))
        q = round(min(left, have), 4)
        if q <= 1e-9:
            continue
        rev = q * price
        if seller is not None:
            seller.gold += rev
            seller.inventory[GOOD] = max(0.0, seller.inventory.get(GOOD, 0.0) - q)
            if hasattr(seller, "revenue_this_turn"):
                seller.revenue_this_turn += rev
            if hasattr(seller, "sold_last_turn"):
                seller.sold_last_turn[GOOD] = seller.sold_last_turn.get(GOOD, 0.0) + q
            name = seller.name
        else:
            ledger.household(paid_to, rev, "water-carriers (aguada)")
            name = CARRIERS                          # not in carriers_sold: that is the town's water (QA F2)
        ledger.outside(ledger.EXTERIOR, rev, "water taken by the fleet (aguada)")
        o.quantity -= q
        left -= q
        took += q
        paid += rev
        sellers[name] = round(sellers.get(name, 0.0) + q, 2)
        records.append({"resource": GOOD, "qty": round(q, 1), "price": round(price, 2), "buyer": FLEET,
                        "seller": name, "tax": 0.0})
        if seller is not None:                   # a guild's floor binds a member's sale to the fleet too (QA F1)
            from c1600.systems.market import TradeRecord
            m.fleet_trades = list(getattr(m, "fleet_trades", None) or []) + [TradeRecord(t, GOOD, FLEET, name, q, price, 0.0)]
    book(sim).aguada = {"wanted": want, "took": round(took, 2), "paid": round(paid, 2), "from": sellers}
    turn_log.setdefault("trades", []).extend(records)
    turn_log.setdefault("events", []).append({
        "name": "AGUADA", "kind": "aguada", "good": GOOD, "qty": round(took, 2), "paid": round(paid, 2),
        "description": ("La flota hace aguada antes de zarpar: toma {:.0f} de agua de {:.0f} que quería, por {:.0f} pesos.".format(
            took, want, paid) if took > 0.5 else "La flota zarpa sin aguada: no quedaba agua en la plaza.")})
    return took


def record(sim: Any, t: int, turn_log: dict) -> None:
    """After the market: the fleet's water on its last turn in port (aguada), then the book into the turn's log."""
    if not on(sim):
        return
    aguada(sim, t, turn_log)                     # before the run-off: the rains' glut can go to the ships
    for c in cisterns(sim):                      # what the market did not take above a cistern's size runs off
        c.run_off()
    turn_log["agua"] = book(sim).snapshot(sim, t)


# --------------------------------------------------------------------------- the briefing
def briefing_line(rec: Optional[dict]) -> List[str]:
    """One line for every house: how full the cisterns are and how long to the rains (plan §3)."""
    if not rec:
        return []
    size = float(rec.get("capacity") or 0.0)
    share = (float(rec.get("held") or 0.0) / size) if size > 0 else 0.0
    n = int(rec.get("turns_to_rains") or 0)
    rains = "rains now" if n == 0 else "rains next turn" if n == 1 else "rains in {} turns".format(n)
    car = rec.get("carriers") or {}
    year = float(rec.get("year_rain") or 1.0)
    year_word = "dry year" if year < config.WATER_DRY_YEAR else "wet year" if year > config.WATER_WET_YEAR else "usual year"
    carriers = ("carriers kept away by the tasa" if car.get("away") else
                "carriers sold {:.0f} at {:.2f}".format(float(car.get("sold") or 0.0), float(car.get("price") or 0.0)))
    # Short on purpose: the briefing has no room to spare (BRIEFING_TOKEN_BUDGET, cerebro_cartagena.py).
    return ["Water:            cisterns {:.0f} of {:.0f} ({:.0%}), {}, {}; {}.".format(
        float(rec.get("held") or 0.0), size, share, rains, year_word, carriers)]
