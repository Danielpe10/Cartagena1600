# -*- coding: utf-8 -*-
"""
c1600/systems/world.py  —  Cartagena | Phase 3A
=========================================
Multi-city map: cities, trade routes, and the arbitrage layer.

Design principles:
  - Each City wraps a Town + a Market + a Governor + a local agent roster
  - A TradeRoute connects two cities with travel time and risk
  - A Merchant agent holds cargo in transit (inventory split: here vs. in_transit)
  - Backwards-compatible: SimEngine still works with city="cartagena" only

Cities (Caribbean):
  cartagena   — cloth manufacturing hub, Spanish Crown seat, alcabala enforced
  havana      — sugar & tobacco entrepôt, Cuba, strong demand for luxury cloth
  port_royal  — English Jamaica, highest prices, high piracy risk
  portobelo   — Silver fair (feria), only 3 months/year, extreme price spikes
  maracaibo   — Cacao and indigo, Venezuelan coast, lower Crown oversight

Trade route travel times (turns at sea, one way). Legs from Cartagena come from
config.SAILING_TURNS, the one table shared with the player's ships:
  cartagena → havana:      2 turns
  cartagena → portobelo:   2 turns  (short haul, silver fair)
  cartagena → maracaibo:   3 turns
  havana    → port_royal:  2 turns
"""

from __future__ import annotations
from dataclasses import dataclass, field
from typing import Dict, List, Optional, Tuple
import random

from c1600.sim.resources import BASE_PRICES, LOCAL_ONLY_GOODS
from c1600.sim.config import SAILING_TURNS as _SAIL


# ---------------------------------------------------------------------------
# City definitions
# ---------------------------------------------------------------------------

@dataclass
class CityProfile:
    """Static geographic/economic properties of a city."""
    name:          str
    display_name:  str
    nation:        str          # "spain" | "england" | "france" | "dutch"
    population:    int
    # Demand multipliers relative to Cartagena baseline (1.0)
    demand_mult:   Dict[str, float] = field(default_factory=dict)
    # Base price modifiers — local scarcity/abundance
    price_bias:    Dict[str, float] = field(default_factory=dict)
    # Alcabala rate (0.0 for non-Spanish ports)
    tax_rate:      float = 0.04
    # Piracy / contraband risk for goods arriving here
    contraband_ok: bool  = False
    # Production specialization hint (for future producer agents)
    specializes_in: List[str] = field(default_factory=list)


CITY_PROFILES: Dict[str, CityProfile] = {
    "cartagena": CityProfile(
        name="cartagena",
        display_name="Cartagena de Indias",
        nation="spain",
        population=8_000,
        demand_mult={"cloth": 1.0, "luxury_cloth": 1.0, "dye": 1.0, "sugar": 0.6},
        price_bias={},                    # baseline
        tax_rate=0.04,
        specializes_in=["cloth", "luxury_cloth"],
    ),
    "havana": CityProfile(
        name="havana",
        display_name="La Habana",
        nation="spain",
        population=12_000,
        demand_mult={"cloth": 1.4, "luxury_cloth": 1.6, "sugar": 0.3, "dye": 1.2},
        # Cloth scarce — weavers are in Cartagena, not Havana
        price_bias={"cloth": +0.76, "luxury_cloth": +0.90, "sugar": -0.35, "dye": +0.20},
        tax_rate=0.04,
        specializes_in=["sugar", "tobacco"],
    ),
    "port_royal": CityProfile(
        name="port_royal",
        display_name="Port Royal",
        nation="england",
        population=6_500,
        demand_mult={"cloth": 1.8, "luxury_cloth": 2.0, "sugar": 0.5, "rum": 1.5},
        # Highest prices, no alcabala, contraband accepted
        price_bias={"cloth": +0.97, "luxury_cloth": +1.10, "dye": +0.35},
        tax_rate=0.00,                    # English port — no Spanish alcabala
        contraband_ok=True,
        specializes_in=["rum", "sugar"],
    ),
    "portobelo": CityProfile(
        name="portobelo",
        display_name="Portobelo",
        nation="spain",
        population=2_000,               # tiny — only booms during Feria
        demand_mult={"cloth": 0.8, "luxury_cloth": 1.2},
        price_bias={"silver": -0.40, "cloth": +0.45, "luxury_cloth": +0.50},   # silver flows out, cheap to buy here
        tax_rate=0.04,
        specializes_in=["silver"],
    ),
    "maracaibo": CityProfile(
        name="maracaibo",
        display_name="Maracaibo",
        nation="spain",
        population=4_000,
        demand_mult={"cloth": 0.9, "luxury_cloth": 0.7},
        # Indigo and cacao abundant and cheap locally
        price_bias={"cloth": +0.60, "luxury_cloth": +0.55, "indigo": -0.45, "cacao": -0.50},
        tax_rate=0.04,
        contraband_ok=True,             # lax Crown enforcement
        specializes_in=["indigo", "cacao"],
    ),
}


# ---------------------------------------------------------------------------
# Trade routes
# ---------------------------------------------------------------------------

@dataclass
class TradeRoute:
    """
    A directional sea lane between two cities.
    Travel takes `travel_turns` turns.
    At each turn at sea, a piracy roll reduces cargo by up to `risk` fraction.
    Storm risk adds independent damage.
    """
    origin:       str
    destination:  str
    travel_turns: int           # turns to cross
    piracy_risk:  float = 0.05  # fraction of cargo lost per turn at sea to pirates
    storm_risk:   float = 0.03  # fraction of cargo destroyed by weather
    toll_rate:    float = 0.0   # additional toll at destination (e.g. Portobelo feria fee)

    @property
    def key(self) -> str:
        return f"{self.origin}→{self.destination}"

    def effective_piracy_risk(self, governor: object = None) -> float:
        """
        Return the effective piracy risk for this route after Governor
        maritime patrol spending is applied.

        Governor.patrols_effectiveness (0.0–1.0) reduces piracy risk by up to
        GOV_PATROLS_PIRACY_REDUCTION at full effectiveness:

          effective = base × (1 − effectiveness × GOV_PATROLS_PIRACY_REDUCTION)

        At zero patrol spending: effective = piracy_risk (unchanged).
        At max patrol spending : effective = piracy_risk × (1 − 0.50) = ×0.50.
        """
        from c1600.sim import config as _cfg
        patrols_eff = getattr(governor, "patrols_effectiveness", 0.0) if governor else 0.0
        reduction   = patrols_eff * _cfg.GOV_PATROLS_PIRACY_REDUCTION
        return self.piracy_risk * max(0.0, 1.0 - reduction)

    def expected_loss(self, governor: object = None) -> float:
        """
        Fraction of cargo expected to be lost per crossing.
        Optionally accounts for Governor maritime patrol reduction.
        """
        eff_piracy = self.effective_piracy_risk(governor)
        per_turn   = eff_piracy + self.storm_risk
        return 1.0 - (1.0 - per_turn) ** self.travel_turns

    def roll_losses(
        self,
        qty:      float,
        rng:      random.Random,
        governor: object = None,
    ) -> Tuple[float, str]:
        """
        Roll per-turn losses. Returns (surviving_qty, event_desc).
        Governor patrol spending reduces effective piracy_risk each turn.
        """
        eff_piracy = self.effective_piracy_risk(governor)
        surviving  = qty
        events     = []
        for _ in range(self.travel_turns):
            if rng.random() < eff_piracy:
                lost = surviving * rng.uniform(0.05, 0.25)
                surviving -= lost
                events.append(f"piracy (-{lost:.1f})")
            if rng.random() < self.storm_risk:
                lost = surviving * rng.uniform(0.02, 0.10)
                surviving -= lost
                events.append(f"storm (-{lost:.1f})")
        surviving = max(0.0, surviving)
        desc = ", ".join(events) if events else "clear passage"
        return surviving, desc


# Canonical route table (both directions defined separately so risk can differ)
TRADE_ROUTES: Dict[str, TradeRoute] = {
    # Cartagena ↔ Havana  (main Spanish Main artery)
    "cartagena→havana":   TradeRoute("cartagena", "havana",   _SAIL["havana"], piracy_risk=0.03, storm_risk=0.01),
    "havana→cartagena":   TradeRoute("havana",   "cartagena", _SAIL["havana"], piracy_risk=0.03, storm_risk=0.01),
    # Cartagena ↔ Portobelo  (silver fair, short haul)
    "cartagena→portobelo": TradeRoute("cartagena", "portobelo", _SAIL["portobelo"], piracy_risk=0.02, storm_risk=0.01),
    "portobelo→cartagena": TradeRoute("portobelo", "cartagena", _SAIL["portobelo"], piracy_risk=0.02, storm_risk=0.01,
                                       toll_rate=0.02),
    # Cartagena ↔ Maracaibo  (Venezuelan coast, contraband friendly)
    "cartagena→maracaibo": TradeRoute("cartagena", "maracaibo", _SAIL["maracaibo"], piracy_risk=0.02, storm_risk=0.02),
    "maracaibo→cartagena": TradeRoute("maracaibo", "cartagena", _SAIL["maracaibo"], piracy_risk=0.02, storm_risk=0.02),
    # Havana ↔ Port Royal  (most lucrative, high piracy)
    "havana→port_royal":   TradeRoute("havana",   "port_royal", 2, piracy_risk=0.06, storm_risk=0.02),
    "port_royal→havana":   TradeRoute("port_royal","havana",     2, piracy_risk=0.06, storm_risk=0.02),
    # Maracaibo ↔ Port Royal  (Dutch/English contraband route)
    "maracaibo→port_royal": TradeRoute("maracaibo","port_royal", 3, piracy_risk=0.04, storm_risk=0.02),
    "port_royal→maracaibo": TradeRoute("port_royal","maracaibo", 3, piracy_risk=0.04, storm_risk=0.02),
}


def get_route(origin: str, destination: str) -> Optional[TradeRoute]:
    key = f"{origin}→{destination}"
    return TRADE_ROUTES.get(key)


def available_routes(from_city: str) -> List[TradeRoute]:
    return [r for r in TRADE_ROUTES.values() if r.origin == from_city]


# ---------------------------------------------------------------------------
# Price discovery across cities
# ---------------------------------------------------------------------------

def city_price(base_price: float, resource: str, city: str) -> float:
    """
    Adjust a base market price for local city conditions.
    Uses the city's price_bias dict + small random noise each call.
    This gives merchants genuine arbitrage opportunities.
    """
    profile = CITY_PROFILES.get(city)
    if profile is None:
        return base_price
    bias = profile.price_bias.get(resource, 0.0)
    return round(base_price * (1.0 + bias), 2)


def arbitrage_spread(resource: str, buy_city: str, sell_city: str,
                     buy_price: float, sell_price: float,
                     governor: object = None) -> Dict:
    """
    Calculate the expected profit of buying in buy_city and selling in sell_city.
    Accounts for route losses and alcabala at destination.
    Governor patrol spending reduces effective piracy risk on the route.
    """
    route = get_route(buy_city, sell_city)
    if route is None:
        return {"viable": False, "reason": "no route"}

    sell_profile = CITY_PROFILES.get(sell_city)
    tax = sell_profile.tax_rate if sell_profile else 0.04

    expected_survive = 1.0 - route.expected_loss(governor)
    gross_revenue    = sell_price * expected_survive
    tax_cost         = gross_revenue * tax
    toll_cost        = sell_price * route.toll_rate
    net_revenue      = gross_revenue - tax_cost - toll_cost

    profit_per_unit  = net_revenue - buy_price
    travel_turns     = route.travel_turns

    return {
        "viable":        profit_per_unit > 0,
        "buy_price":     buy_price,
        "sell_price":    sell_price,
        "net_revenue":   round(net_revenue, 2),
        "profit_unit":   round(profit_per_unit, 2),
        "travel_turns":  travel_turns,
        "expected_loss": round(route.expected_loss(), 3),
        "route":         route.key,
        "reason":        "ok" if profit_per_unit > 0 else "unprofitable",
    }


# ---------------------------------------------------------------------------
# World singleton — holds all city states for a run
# ---------------------------------------------------------------------------

class World:
    """
    Lightweight container for multi-city state.
    In Phase 3A only Cartagena is fully simulated;
    other cities are price oracles that Merchants can trade with.
    """

    def __init__(self, active_cities: List[str] = None, seed: int = 1700):
        self.cities  = active_cities or ["cartagena"]
        self.rng     = random.Random(seed + 777)
        # Current market prices per city per resource
        # Starts at city_price(BASE_PRICES[r], r, city) + noise
        self._prices: Dict[str, Dict[str, float]] = {}
        for city in CITY_PROFILES:
            self._prices[city] = {
                r: city_price(BASE_PRICES[r], r, city)
                for r in BASE_PRICES
                if r not in LOCAL_ONLY_GOODS          # water is not quoted abroad (resources.LOCAL_ONLY_GOODS)
            }
        # Tracks cumulative units delivered to each city this turn.
        # Used by nudge_external_prices() to model market saturation:
        # if Cartagena merchants flood Havana with 40 cloth/turn,
        # Havana's price gradually softens, closing the arbitrage.
        self._turn_deliveries: Dict[str, Dict[str, float]] = {
            c: {} for c in CITY_PROFILES
        }

    def get_price(self, resource: str, city: str) -> float:
        return self._prices.get(city, {}).get(resource, BASE_PRICES.get(resource, 0.0))

    def set_price(self, resource: str, city: str, price: float) -> None:
        if city not in self._prices:
            self._prices[city] = {}
        self._prices[city][resource] = price

    def price_snapshot(self, city: str) -> Dict[str, float]:
        """Return all prices for a city (for agent context / HTML)."""
        return dict(self._prices.get(city, {}))

    def record_delivery(self, resource: str, quantity: float, city: str) -> None:
        """
        Record a merchant delivery to an external city this turn.
        Called by Merchant._deliver() for every arrived shipment.
        Accumulated per turn; reset each turn by the engine.
        """
        d = self._turn_deliveries.setdefault(city, {})
        d[resource] = d.get(resource, 0.0) + quantity

    def reset_deliveries(self) -> None:
        """Clear the delivery ledger at the start of each turn."""
        for city in self._turn_deliveries:
            self._turn_deliveries[city] = {}

    def nudge_external_prices(self) -> None:
        """
        Each turn, external city prices drift slightly — creating
        time-varying arbitrage windows. Active simulation cities
        set their own prices via market.clear().

        Market saturation: if merchants flood a city with a commodity,
        that city's price softens toward base, narrowing the arbitrage.
        The saturation pressure scales with delivered quantity relative
        to the city's demand_mult.  Effect is capped and gradual so
        routes remain viable but can't be farmed indefinitely.
        """
        for city, prices in self._prices.items():
            if city in self.cities:
                continue   # simulated cities set their own prices
            profile = CITY_PROFILES[city]
            delivered = self._turn_deliveries.get(city, {})
            for resource, price in prices.items():
                base   = BASE_PRICES.get(resource, price)
                bias   = profile.price_bias.get(resource, 0.0)
                centre = base * (1.0 + bias)
                # Mean-reverting random walk ±1.5%
                drift  = self.rng.gauss(0, 0.015)
                revert = (centre - price) * 0.12   # pull toward centre
                # ── Saturation pressure from incoming cargo ─────────────
                # Each unit delivered above a baseline (10 units/turn)
                # pushes price down by 0.4% — capped at -8% per turn.
                # Represents Havana's local market absorbing Cartagena exports.
                qty_in   = delivered.get(resource, 0.0)
                baseline = 10.0 * profile.demand_mult.get(resource, 1.0)
                surplus  = max(0.0, qty_in - baseline)
                saturation_pressure = -min(0.08, surplus * 0.004) * price
                new_price = max(base * 0.40, price + drift * price + revert + saturation_pressure)
                self._prices[city][resource] = round(new_price, 2)

    def best_sell_city(self, resource: str, exclude: str = None) -> Tuple[str, float]:
        """Find the city currently paying most for a resource."""
        best_city  = exclude or "cartagena"
        best_price = 0.0
        for city, prices in self._prices.items():
            if city == exclude:
                continue
            p = prices.get(resource, 0.0)
            if p > best_price:
                best_price = p
                best_city  = city
        return best_city, best_price

    def snapshot(self) -> Dict:
        """Serialisable snapshot for log export."""
        return {city: dict(prices) for city, prices in self._prices.items()}
