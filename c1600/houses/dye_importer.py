# -*- coding: utf-8 -*-
"""
c1600/houses/dye_importer.py  --  Cartagena | DyeImporter Agent
=================================================================
A foreign merchant who arrives periodically with a cargo of dye
(and sometimes foreign_cloth) from Curaçao, Jamaica, or Seville.

Mechanics
---------
  - Arrives every IMPORTER_ARRIVAL_MIN to IMPORTER_ARRIVAL_MAX turns.
  - Has a departure deadline: IMPORTER_PORT_TURNS turns in port.
  - Prices down each unsold turn toward market.
  - On the final turn (turns_remaining == 0), force-sells all
    remaining inventory at IMPORTER_DESPERATION_MULT × ask.
  - After departing, schedules the next arrival.

The departure deadline is the critical mechanic:
  - Importer arrives at high price (market × 1.20).
  - Each unsold turn decays price by IMPORTER_PRICE_DECAY (8%/turn).
  - Turn 6 (departure): dumps everything at 55% of ask.
  This creates natural dye price spikes on arrival and crashes on
  departure — the volatility that was missing in Phase 1.

foreign_cloth mechanic
----------------------
  40% of shipments carry foreign_cloth alongside dye.
  foreign_cloth bypasses the alcabala system (agent_type="foreign"
  pays ALCABALA_VIENTO on it, not ordinaria, but it still provides
  the Crown with a supply-side signal in Phase 3).
  It competes with locally-made cloth on price — typically slightly
  cheaper (no production cost, but higher transport cost reflected
  in base price).

Information asymmetry
---------------------
  Sees: current dye price, turns_remaining, cargo on hand.
  Does NOT see: Weaver dye inventories, luxury cloth demand.

agent_type = "foreign" — pays ALCABALA_VIENTO on sales.
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING, List, Optional

from c1600.sim import config
from c1600.sim.resources import BASE_PRICES
from c1600.houses.base import Agent

if TYPE_CHECKING:
    from c1600.systems.market import Market
    from c1600.systems.town import Town


class DyeImporter(Agent):
    """
    Periodic foreign merchant carrying dye and optional foreign cloth.

    Parameters
    ----------
    profile       : AgentProfile
    starting_gold : initial gold
    rng           : random.Random from SimEngine
    """

    def __init__(
        self,
        profile:       object,
        starting_gold: float,
        rng:           random.Random,
    ) -> None:
        super().__init__(profile, starting_gold)
        self.agent_type = "foreign"   # pays ALCABALA_VIENTO

        self._rng:             random.Random = rng

        # Docking state
        self.docked:           bool  = False
        self.turns_remaining:  int   = 0
        self._next_arrival:    int   = 0   # absolute turn number

        # Current cargo ask prices (set fresh each arrival)
        self.ask_prices["dye"]           = BASE_PRICES["dye"]
        self.ask_prices["foreign_cloth"] = BASE_PRICES["foreign_cloth"]

        # Schedule first arrival
        self._schedule_next_arrival(current_turn=0)

    # ------------------------------------------------------------------
    # Arrival scheduling
    # ------------------------------------------------------------------

    def _schedule_next_arrival(self, current_turn: int) -> None:
        """Set the next arrival turn randomly within the configured range."""
        interval = self._rng.randint(
            config.IMPORTER_ARRIVAL_MIN,
            config.IMPORTER_ARRIVAL_MAX,
        )
        self._next_arrival = current_turn + interval

    def should_dock(self, current_turn: int) -> bool:
        """True if the ship should arrive this turn."""
        return not self.docked and current_turn >= self._next_arrival

    def dock(self, current_turn: int) -> str:
        """
        The ship arrives. Load cargo and set initial ask prices.
        Returns a log string for the event chronicle.
        """
        self.docked          = True
        self.turns_remaining = config.IMPORTER_PORT_TURNS

        # Load dye cargo
        dye_qty = self._rng.randint(
            config.IMPORTER_DYE_MIN,
            config.IMPORTER_DYE_MAX,
        )
        self.inventory["dye"] = float(dye_qty)

        # Maybe carry foreign_cloth
        carries_cloth = self._rng.random() < config.IMPORTER_FOREIGN_CLOTH_PROB
        if carries_cloth:
            cloth_qty = self._rng.randint(
                config.IMPORTER_FOREIGN_CLOTH_MIN,
                config.IMPORTER_FOREIGN_CLOTH_MAX,
            )
            self.inventory["foreign_cloth"] = float(cloth_qty)
            cloth_note = f" + {cloth_qty} foreign_cloth"
        else:
            self.inventory["foreign_cloth"] = 0.0
            cloth_note = ""

        # Set initial ask prices: market × (1 + initial markup)
        self.ask_prices["dye"]           = round(
            BASE_PRICES["dye"] * (1.0 + config.IMPORTER_INITIAL_MARKUP), 2
        )
        self.ask_prices["foreign_cloth"] = round(
            BASE_PRICES["foreign_cloth"] * (1.0 + config.IMPORTER_INITIAL_MARKUP), 2
        )

        return (
            f"Foreign ship arrives with {dye_qty} casks of dye{cloth_note}. "
            f"Asking {self.ask_prices['dye']:.2f} PoE/cask."
        )

    # ------------------------------------------------------------------
    # Market interface — DyeImporter buys nothing
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        return 0.0

    # ------------------------------------------------------------------
    # Decision: price each turn in port
    # ------------------------------------------------------------------

    def update_price(self, market: "Market") -> str:
        """
        Adjust ask prices each turn in port.

        Strategy:
          - Start at market × (1 + INITIAL_MARKUP).
          - Decay by PRICE_DECAY % each turn unsold.
          - On final turn: slash to DESPERATION_MULT × current ask.
          - Never go below base × PRICE_FLOOR_MULT.

        Returns a log string.
        """
        if not self.docked or self.bankrupt:
            return ""

        parts: List[str] = []

        for resource in ("dye", "foreign_cloth"):
            qty = self.inventory.get(resource, 0.0)
            if qty <= 0:
                continue

            current_ask = self.ask_prices[resource]
            sold_last   = self.sold_last_turn.get(resource, 0.0)
            floor       = BASE_PRICES[resource] * config.PRICE_FLOOR_MULT

            if self.turns_remaining <= 1:
                # Desperation: slash price to move cargo
                new_ask = max(floor, current_ask * config.IMPORTER_DESPERATION_MULT)
            elif sold_last == 0:
                # Nothing sold last turn — drop price
                new_ask = max(floor, current_ask * (1.0 - config.IMPORTER_PRICE_DECAY))
            else:
                # Some sold — hold price steady
                new_ask = current_ask

            self.ask_prices[resource] = round(new_ask, 2)
            parts.append(f"{resource}@{new_ask:.2f}")

        if parts:
            return f"Port day {config.IMPORTER_PORT_TURNS - self.turns_remaining + 1}: " \
                   f"asking {', '.join(parts)} PoE."
        return ""

    # ------------------------------------------------------------------
    # Decision: post sell orders
    # ------------------------------------------------------------------

    def post_sell_orders(self, market: "Market") -> str:
        """Post all available cargo to the sell order book."""
        if not self.docked or self.bankrupt:
            return ""

        posted: List[str] = []
        for resource in ("dye", "foreign_cloth"):
            qty = self.inventory.get(resource, 0.0)
            if qty <= 0:
                continue
            market.post_sell_order(
                self.id, resource, qty, self.ask_prices[resource]
            )
            posted.append(f"{qty:.0f}×{resource}")

        if not posted:
            return "Cargo exhausted."
        return "Posted: " + ", ".join(posted) + "."

    # ------------------------------------------------------------------
    # Departure
    # ------------------------------------------------------------------

    def tick_port(self, current_turn: int) -> Optional[str]:
        """
        Count down port turns. Returns departure message when leaving,
        None otherwise. Schedules the next arrival on departure.
        """
        if not self.docked:
            return None

        self.turns_remaining -= 1

        if self.turns_remaining <= 0:
            # Depart — dump any remaining cargo by selling at floor in
            # the next market clear (desperation price already set)
            remaining_dye   = self.inventory.get("dye", 0.0)
            remaining_cloth = self.inventory.get("foreign_cloth", 0.0)

            self.docked = False
            self.inventory["dye"]           = 0.0
            self.inventory["foreign_cloth"] = 0.0
            self._schedule_next_arrival(current_turn)

            note = ""
            if remaining_dye > 0 or remaining_cloth > 0:
                dumped = []
                if remaining_dye > 0:
                    dumped.append(f"{remaining_dye:.0f} dye")
                if remaining_cloth > 0:
                    dumped.append(f"{remaining_cloth:.0f} foreign_cloth")
                note = f" (abandoned {', '.join(dumped)} on the dock)"

            next_in = self._next_arrival - current_turn
            return (
                f"Foreign ship departs Cartagena{note}. "
                f"Next expected in ~{next_in} turns."
            )

        return None
