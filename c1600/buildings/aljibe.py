# -*- coding: utf-8 -*-
"""
c1600/buildings/aljibe.py  —  Cartagena | The cistern (aljibe), water's only stage
=================================================================================
Plan step 2 (docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md §3; ruling E43: water is a good).

An aljibe is a farm by stage (building_type "farm", chain WATER_CHAIN): the house's turn runs it with its
other farms. What differs from a field:
- **The rains fill it, not hands.** Each turn it takes its share of the year's catch for the season
  (config.ALJIBE_FILL_BY_SEASON; the dry season is seasons 1-2, January to June), times the year's
  rain (agua.WaterBook, one roll a year for the whole city). A season's rain can be more than the cistern
  holds: what does not fit may be sold as it falls, and what is left above its size after the market runs
  off (`run_off`, called by agua.record).
- **It keeps its water.** A rule-driven owner sells what is above the share of the cistern it keeps for
  the season (ALJIBE_KEEP_BY_SEASON): full going into the dry season, empty at its end.
- **Its price follows how full it is.** In the dry season the owner asks more as the cistern empties
  (ALJIBE_DRY_MARKUP); the plaza's price, which the water-carriers set when the cisterns run short,
  pulls it up as for any farm.
- A few hands draw and carry the water (ALJIBE_HANDS_PER_SIZE); without them nothing is sold.

An agent owner moves it with the verbs it has: PRICE sets the ask, and then the whole cistern is offered
at that price (the price, not the stock, rations it); DUMP empties it.
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES
from c1600.buildings.farm import Farm

if TYPE_CHECKING:
    from c1600.systems.market import Market
    from c1600.systems.town import Town


class Aljibe(Farm):
    """A cistern. `land` is its size: it holds land × ALJIBE_UNITS_PER_SIZE and catches
    land × ALJIBE_CATCH_PER_SIZE in a year of usual rain."""

    def __init__(self, chain=None, land: int = 4, workers: int = 0, rng=None, construction_cost: float = None) -> None:
        super().__init__(chain=chain, land=land, workers=workers, rng=rng, construction_cost=construction_cost)
        # Set each turn by agua.WaterBook.step before the houses decide (season 1..4, the year's rain).
        self.season: int = 1
        self.year_rain: float = 1.0
        self.caught: float = 0.0           # what the rains put in this turn
        self.spilled: float = 0.0          # what ran off a full cistern this turn
        self.lost: float = 0.0             # what the dry season took from it this turn (ALJIBE_DRY_LOSS, E76)
        # A stone tank, not a thatched field (E50). Every path that builds or rebuilds one asks agua.material /
        # agua.rebuild_material; the 1586 start spares it (agua.spared_1586, E51).
        self.material: str = config.ALJIBE_MATERIAL

    # ------------------------------------------------------------------ sizes
    @property
    def capacity(self) -> float:
        return float(self.land) * float(config.ALJIBE_UNITS_PER_SIZE)

    @property
    def stock(self) -> float:
        return float(self.inventory.get(self.chain.raw, 0.0))

    def catch_for(self, season: int, year_rain: float) -> float:
        """What the rains of this season put in a cistern of this size, in a year of this rain."""
        share = config.ALJIBE_FILL_BY_SEASON[(int(season) - 1) % len(config.ALJIBE_FILL_BY_SEASON)]
        return float(self.land) * float(config.ALJIBE_CATCH_PER_SIZE) * float(share) * max(0.0, float(year_rain))

    # ------------------------------------------------------------------ lifecycle
    def decide_planting(self, market: "Market") -> str:
        """A cistern is not planted. While water is dear and the cistern under ALJIBE_GROW_BELOW of its size, its owner enlarges it by
        one unit of size (ALJIBE_GROW_COST, paid to the masons: construction), at most LAND_MAX_FIELDS, and then
        waits FARMER_COMMIT_TURNS as a farm does before it looks again. Off with ALJIBE_GROWS."""
        if not getattr(config, "ALJIBE_GROWS", False) or self.bankrupt or self.owner is None:
            return ""
        if self._grow_lock > 0:
            self._grow_lock -= 1
            return ""
        dear = market.get_price(self.chain.raw) >= BASE_PRICES[self.chain.raw] * config.LAND_INVEST_THRESHOLD
        if (dear and self.stock < self.capacity * config.ALJIBE_GROW_BELOW and self.land < config.LAND_MAX_FIELDS
                and self.owner.gold >= config.ALJIBE_GROW_COST * 2):
            self.land += 1
            self._deduct(config.ALJIBE_GROW_COST, "capital investment")
            self._grow_lock = config.FARMER_COMMIT_TURNS
            return "Aljibe: enlarged to {} units of size.".format(self.land)
        return ""

    def decide_hiring(self, town: "Town") -> str:
        """A few hands to draw and carry the water, as long as the house can pay them."""
        if self.bankrupt:
            return ""
        if self.player_worker_target is not None:
            self.workers = min(self.player_worker_target, int(self._capacity_top))
            return "Aljibe: trabajadores fijados → {}.".format(self.workers)
        ideal = max(1, int(math.ceil(self.land * float(config.ALJIBE_HANDS_PER_SIZE))))
        if self.gold < ideal * config.WORKER_UPKEEP * config.HIRE_SUSTAINABILITY_TURNS:
            ideal = max(1, int(self.gold / max(1e-9, config.WORKER_UPKEEP * config.HIRE_SUSTAINABILITY_TURNS)))
        diff = ideal - self.workers
        if diff > 0:
            can = min(diff, town.available_workers())
            if can > 0:
                self.workers += can
                self._capacity_top = max(self._capacity_top, self.workers)
                return "Aljibe: hired {} water-drawers (total {}).".format(can, self.workers)
            return ""
        if diff < 0:
            self.workers = ideal
            return "Aljibe: released {} (total {}).".format(-diff, self.workers)
        return ""

    def produce(self) -> str:
        """The rains of the season fill the cistern up to its size; hands are not needed for that."""
        if self.bankrupt:
            return ""
        from c1600.systems import obras as _obras
        raw = self.chain.raw
        caught = round(self.catch_for(self.season, self.year_rain) * _obras.output_factor(self), 2)
        self.caught, self.spilled = caught, 0.0
        # The dry season takes its share of what the cistern holds before the market (E76): evaporation, leaks,
        # the owners' own households.
        dry = int(self.season) in tuple(config.WATER_DRY_SEASONS)
        self.lost = round(self.stock * float(config.ALJIBE_DRY_LOSS), 2) if dry else 0.0
        if self.lost > 0:
            self.inventory[raw] = round(self.stock - self.lost, 2)
        self._rainfall = float(self.year_rain)
        self.inventory[raw] = round(self.stock + caught, 2)       # above its size until the market: sold as it falls
        self.production_this_turn[raw] = caught
        if caught <= 0:
            return "Aljibe: no rain this season ({:.0f} of {:.0f} held).".format(self.stock, self.capacity)
        return "Aljibe: the rains put {:.1f} in; {:.0f} on hand, {:.0f} its size.".format(caught, self.stock, self.capacity)

    def run_off(self) -> float:
        """After the market: what is above the cistern's size runs off. Returns it."""
        over = max(0.0, self.stock - self.capacity)
        if over > 0:
            self.inventory[self.chain.raw] = round(self.capacity, 2)
        self.spilled = round(over, 2)
        return self.spilled

    def keep_share(self) -> float:
        """The share of the cistern a rule-driven owner keeps back this season."""
        k = config.ALJIBE_KEEP_BY_SEASON
        return float(k[(int(self.season) - 1) % len(k)])

    def decide_pricing(self, market: "Market", peers: list) -> str:
        if self.bankrupt:
            return ""
        raw = self.chain.raw
        base = BASE_PRICES[raw]
        if self.stock <= 0:
            return ""
        market_price = market.get_price(raw)
        anchor = base + 0.5 * max(0.0, market_price - base)          # the farm's damped anchor
        dry = int(self.season) in tuple(config.WATER_DRY_SEASONS)
        empty = 1.0 - min(1.0, self.stock / max(1e-9, self.capacity))
        # What will run off unsold if it is not sold now is sold cheaper: down to ALJIBE_GLUT_CUT off the anchor
        # when all that is offered is overflow.
        over = max(0.0, self.stock - self.capacity)
        glut = over / max(1e-9, self.sell_quantity()) if self.sell_quantity() > 0 else 0.0
        ask = anchor * (1.0 + (float(config.ALJIBE_DRY_MARKUP) * empty if dry else 0.0))
        ask *= 1.0 - float(config.ALJIBE_GLUT_CUT) * min(1.0, glut)
        ask = min(ask, base * self.chain.price_ceil_mult)
        ask = max(ask, base * config.PRICE_FLOOR_MULT)
        self.ask_prices[raw] = round(ask, 2)
        return "Aljibe: priced water @ {:.2f}.".format(self.ask_prices[raw])

    def sell_quantity(self) -> float:
        """What the owner offers this turn: under an agent's price, all of it (the price rations it);
        else what is above the season's keep. Nothing without a hand to draw it."""
        if self.workers <= 0:
            return 0.0
        if self.chain.raw in self.player_price_targets:
            return self.stock
        return max(0.0, self.stock - self.capacity * self.keep_share())

    def post_sell_orders(self, market: "Market") -> str:
        if self.bankrupt:
            return ""
        raw = self.chain.raw
        qty = round(self.sell_quantity(), 2)
        if qty < 0.5:
            return ""
        ask = self.player_price_targets.get(raw, self.ask_prices.get(raw, BASE_PRICES[raw]))
        market.post_sell_order(self.owner.id, raw, qty, ask)
        return "Aljibe: selling {:.1f} water @ {:.2f}.".format(qty, ask)

    def snapshot(self) -> dict:
        base = super().snapshot()
        base.update({"capacity": round(self.capacity, 1), "stock": round(self.stock, 1), "season": self.season,
                     "year_rain": round(self.year_rain, 2), "caught": self.caught, "spilled": self.spilled})
        return base


def make_farm(chain, land: int, rng=None) -> Farm:
    """A stage-1 building for this chain: an aljibe for water, a farm for any other."""
    if getattr(chain, "name", None) == "water":
        return Aljibe(chain=chain, land=land, rng=rng)
    return Farm(chain=chain, land=land, rng=rng)
