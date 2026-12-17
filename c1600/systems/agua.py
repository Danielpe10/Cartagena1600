"""
c1600/systems/agua.py -- the city's water: the year's rain, the cisterns and the water-carriers
(docs/PLAN_FLEET_WATER_ABASTO_CENSOS.md §3; ruling E43: water is a good, not a gauge).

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
  AGUADOR_SHARE of the town's usual demand (by its buyers, the fleet's people too). They are poor men:
  what the town pays them goes to the poor stratum (ledger.household), so no peso leaves the city.
  They sell after cheaper cistern water, by the market's own order. A tasa under their price keeps them
  away: a cap without supply makes a shortage (plan §3).
- Each turn the book writes the cisterns, the year's rain and the carriers' sales into turn_log["agua"],
  and every house's briefing has one line of it (`briefing_line`).

Not here yet: what ships take before sailing (the aguada), and water as a second row of the abasto.
"""
from __future__ import annotations

from typing import Any, Dict, List, Optional

from c1600.sim import config, ledger
from c1600.sim.resources import BASE_PRICES

GOOD = "water"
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


def turns_to_rains(turn: int) -> int:
    """Turns from this one to the first season of the rains (0 in the wet season)."""
    s, year = season_of(turn), max(1, int(config.TURNS_PER_YEAR))
    if s not in tuple(config.WATER_DRY_SEASONS):
        return 0
    return (int(config.WATER_RAIN_ROLL_SEASON) - s) % year


def cisterns(sim: Any) -> List[Any]:
    """Every aljibe of a live house."""
    from c1600.buildings.aljibe import Aljibe
    out = []
    for a in getattr(sim, "agents", None) or []:
        if getattr(a, "bankrupt", False):
            continue
        out.extend(b for b in getattr(a, "buildings", []) or [] if isinstance(b, Aljibe))
    return out


def carriers_quantity(town: Any) -> float:
    """Units a turn the water-carriers can bring: AGUADOR_SHARE of the usual demand, by the town's buyers."""
    buyers = float(getattr(town, "consumer_population", getattr(town, "population", config.DEMAND_SCALE_POP)))
    return round(float(config.AGUADOR_SHARE) * float(config.BASE_WATER_DEMAND) * buyers
                 / max(1.0, float(config.DEMAND_SCALE_POP)), 2)


def carriers_price() -> float:
    return round(BASE_PRICES[GOOD] * float(config.AGUADOR_PRICE_MULT), 2)


class WaterBook:
    def __init__(self) -> None:
        self.year_rain: float = 1.0          # this year's rain against the usual (1.0)
        self.rain_year: Optional[int] = None  # the turn it was rolled
        self.carried: float = 0.0            # what the carriers sold this turn
        self.carried_paid: float = 0.0
        self.offered: float = 0.0
        self.away: bool = False              # a tasa under their price kept them away this turn

    # ------------------------------------------------------------------ each turn, before the houses
    def step(self, sim: Any, turn: int) -> None:
        if not on(sim):
            return
        season = season_of(turn)
        if season == int(config.WATER_RAIN_ROLL_SEASON):
            rng = getattr(sim, "rng", None)
            g = rng.gauss(float(config.WATER_YEAR_RAIN_MEAN), float(config.WATER_YEAR_RAIN_STD)) if rng else 1.0
            self.year_rain = round(min(float(config.WATER_YEAR_RAIN_MAX), max(float(config.WATER_YEAR_RAIN_MIN), g)), 3)
            self.rain_year = int(turn)
        for c in cisterns(sim):
            c.season, c.year_rain = season, self.year_rain
        self.carried = self.carried_paid = self.offered = 0.0
        self.away = False

    # ------------------------------------------------------------------ the market (Market.clear)
    def post_carriers(self, market: Any, town: Any, tasas: Optional[Dict[str, float]]) -> None:
        """The carriers' offer for this turn, after the tasas are applied (a cap under their price keeps
        them away)."""
        allowed = getattr(town, "allowed_goods", None)
        if not getattr(config, "WATER_ON", False) or (allowed is not None and GOOD not in allowed):
            return
        price, qty = carriers_price(), carriers_quantity(town)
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
                "carriers": {"offered": self.offered, "sold": self.carried, "paid": self.carried_paid,
                             "price": carriers_price(), "away": self.away},
                "cisterns": {c.owner.name: {"held": round(c.stock, 1), "size": round(c.capacity, 1)} for c in cs
                             if getattr(c, "owner", None) is not None}}


def profit_draw_frac(house: Any) -> float:
    """The share of a house's turn profit its owner household draws (engine, "house profits").

    A house that holds nothing but cisterns has no inputs to buy and little to build: its owner, a convent or a
    notable, lives off the water (ALJIBE_PROFIT_DRAW). Kept in the house, that money left circulation and the
    merchants who sell to the households missed it. Every other house draws AGENT_PROFIT_HIGH_FRAC.
    """
    from c1600.buildings.aljibe import Aljibe
    blds = list(getattr(house, "buildings", None) or [])
    if config.WATER_ON and blds and all(isinstance(b, Aljibe) for b in blds):
        return max(config.AGENT_PROFIT_HIGH_FRAC, config.ALJIBE_PROFIT_DRAW)
    return config.AGENT_PROFIT_HIGH_FRAC


def book(sim: Any) -> WaterBook:
    """The world's book (a world saved before water gets one)."""
    if getattr(sim, "agua", None) is None:
        sim.agua = WaterBook()
    return sim.agua


def turn(sim: Any, t: int) -> None:
    """Before the houses decide: the year's rain and the season reach every cistern; the market learns the book."""
    if not on(sim):
        return
    b = book(sim)
    sim.market.agua = b
    # A world saved before water has a market with no water row (QA 2026-12-17, F2).
    sim.market.price_history.setdefault(GOOD, [])
    sim.market.last_price.setdefault(GOOD, BASE_PRICES[GOOD])
    b.step(sim, t)


def record(sim: Any, t: int, turn_log: dict) -> None:
    """After the market: the book into the turn's log."""
    if not on(sim):
        return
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
