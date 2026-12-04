# -*- coding: utf-8 -*-
"""
buildings/farm.py  —  Cartagena | Farm Building (Stage 1)
=================================================================
Physical farm / hacienda / plantation owned by a Hacendado Casa.

Produces one raw crop per turn (chain.raw) from owned fields,
using seasonal rainfall and hired labour.  All gold accounting
and inventory flow through the owning Casa via Building.owner.

Lifecycle (called by Casa.decide_turn each turn)
────────────────────────────────────────────────
  decide_planting(market)  → land expansion decision (buy new fields)
  decide_hiring(town)      → seasonal labour proportional to active fields
  produce()                → harvest chain.raw → owner.inventory
  decide_pricing(mkt, peers) → set ask_prices for chain.raw
  post_sell_orders(market) → post sell offers to market
  pay_upkeep()             → inherited from Building (workers × WORKER_UPKEEP)

Migration notes (from agents/cotton_farmer.py)
───────────────────────────────────────────────
  self.inventory      → self.owner.inventory   (Building property)
  self.gold           → self.owner.gold        (Building property)
  self.bankrupt       → self.owner.bankrupt    (Building property)
  self.gold += rev    → self._credit(rev)
  self.gold -= cost   → self._deduct(cost, label)
  market.post_sell_order(self.id, ...) → market.post_sell_order(self.owner.id, ...)
  _hold_turns         → per-building dict (not inherited from Agent anymore)
  sold_last_turn      → self.owner.sold_last_turn (Building property)
"""

from __future__ import annotations

import random
from typing import TYPE_CHECKING, Dict

import config
import obras as _obras
from resources import BASE_PRICES, CommodityChain, TEXTILES_CHAIN
from buildings.base import Building

if TYPE_CHECKING:
    from market import Market
    from town import Town


class Farm(Building):
    """
    Stage-1 agricultural building.  Grows chain.raw for sale to Processors.

    Parameters
    ----------
    chain   : CommodityChain — which crop this farm grows (default: TEXTILES_CHAIN)
    land    : number of fields owned by this farm
    workers : initial hired labour count
    rng     : random.Random instance shared from SimEngine (rainfall)
    """

    building_type:     str   = "farm"
    construction_cost: float = config.FARM_CONSTRUCTION_COST

    def __init__(
        self,
        chain:   CommodityChain     = None,
        land:    int                = 2,
        workers: int                = 0,
        rng:     random.Random      = None,
        construction_cost: float    = None,
    ) -> None:
        super().__init__(
            chain=chain or TEXTILES_CHAIN,
            workers=workers,
            construction_cost=construction_cost,
        )

        self.land:  int           = int(land)
        self._rng:  random.Random = rng or random.Random()

        # Per-chain yield constant (e.g. raw_cotton yield per field per turn)
        self._yield_per_field: float = self.chain.yield_per_field

        # Rainfall rolled each harvest
        self._rainfall: float = 1.0

        # ── Commitment / stability trackers ───────────────────────────────
        # Grow-lock: remaining turns before land expansion is reviewed.
        # Mirrors a seasonal crop cycle — you can't pivot mid-harvest.
        self._grow_lock: int = 0

        # Nosale streak: consecutive turns with zero sales of chain.raw.
        # When it exceeds FARMER_NOSALE_CUTBACK the farm sheds workers.
        self._nosale_streak: int = 0

        # Overstock streak: consecutive turns where inv_raw > 2 × weekly_yield.
        # Triggers gentle worker shedding even when SOME sales occur (partial clearing).
        self._overstock_streak: int = 0

        # Per-resource hold counter (was on Agent base; Farm owns it now).
        # Tracks how many turns each good has sat unsold.
        self._hold_turns: Dict[str, int] = {}

    # ------------------------------------------------------------------
    # Decision 0: planting / land expansion  (called before decide_hiring)
    # ------------------------------------------------------------------

    def decide_planting(self, market: "Market") -> str:
        """
        All fields planted with chain.raw every turn (single-crop farm).
        Optionally buy a new field when conditions are profitable.

        Commitment rules
        ----------------
        * Grow-lock counts down each turn; expansion reviewed only when
          it reaches zero (mirrors a seasonal growing cycle).
        * Overstock guard: skip expansion if unsold inventory already
          exceeds FARMER_OVERSTOCK_TURNS × weekly output.
        """
        if self.bankrupt:
            return "BANKRUPT — no planting."

        raw        = self.chain.raw
        crop_price = market.get_price(raw)
        base       = BASE_PRICES[raw]

        # Tick down grow-lock every turn
        if self._grow_lock > 0:
            self._grow_lock -= 1
            return (
                f"Farm: all {self.land} fields → {raw}. "
                f"[committed {self._grow_lock}t]"
            )

        # ── Overstock guard ─────────────────────────────────────────────
        weekly_yield = self.land * self._yield_per_field
        inv_raw      = self.inventory.get(raw, 0.0)
        overstocked  = inv_raw > weekly_yield * config.FARMER_OVERSTOCK_TURNS

        # Land expansion: buy when price premium justifies it AND we are
        # not sitting on a growing pile of unsold crop.
        expanded = False
        if (
            not overstocked
            and self.land < config.LAND_MAX_FIELDS
            and self.gold >= config.LAND_COST_PER_FIELD * 2
            and crop_price >= base * config.LAND_INVEST_THRESHOLD
        ):
            self.land += 1
            self._deduct(config.LAND_COST_PER_FIELD, "land purchase")
            expanded = True

        # Start a new growing season — commit for FARMER_COMMIT_TURNS
        self._grow_lock = config.FARMER_COMMIT_TURNS

        if expanded:
            return (
                f"Farm: bought new field ({raw} @ {crop_price:.2f} PoE, "
                f"cost {config.LAND_COST_PER_FIELD:.0f} PoE). "
                f"All {self.land} fields → {raw}."
            )
        if overstocked:
            return (
                f"Farm: all {self.land} fields → {raw}. "
                f"[overstock {inv_raw:.0f}/{weekly_yield * config.FARMER_OVERSTOCK_TURNS:.0f}"
                f" — no expansion]"
            )
        return f"Farm: all {self.land} fields → {raw}."

    # ------------------------------------------------------------------
    # Decision 1: hiring  (Building lifecycle)
    # ------------------------------------------------------------------

    def decide_hiring(self, town: "Town") -> str:
        """
        Hire seasonal labour — one worker per field.
        Scale back if gold is tight OR if crop has gone unsold for several
        consecutive turns (nosale streak) to avoid paying crew on dead stock.
        """
        if self.bankrupt:
            return "Farm BANKRUPT — no hiring."

        # ── Player override: lock workers to player-set target ────────────
        if self.player_worker_target is not None:
            target = min(self.player_worker_target, int(self._capacity_top))
            self.workers = target
            return f"Farm: trabajadores fijados por jugador → {self.workers}."

        raw = self.chain.raw

        # ── Nosale-streak workforce cutback ─────────────────────────────
        if self.sold_last_turn.get(raw, 0.0) > 0:
            self._nosale_streak = 0
        else:
            self._nosale_streak += 1

        inv_raw      = self.inventory.get(raw, 0.0)
        weekly_yield = max(1.0, self.land * self._yield_per_field)

        # Overstock streak: independent of nosale — counts turns where stockpile
        # exceeds 2× weekly yield even when partial sales are clearing some units.
        if inv_raw > weekly_yield * 2:
            self._overstock_streak += 1
        else:
            self._overstock_streak = 0

        # Skeleton crew: classic nosale + large stockpile
        critically_overstocked = (
            self._nosale_streak >= config.FARMER_NOSALE_CUTBACK
            and inv_raw > weekly_yield * 2
        )

        # Gentle shedding: partial-clearing stockpile growing for ≥ 2 turns
        gentle_overstock = (
            self._overstock_streak >= 2
            and inv_raw > weekly_yield          # still > 1 week of output unsold
        )

        base_ideal    = max(1, self.land * config.WORKERS_PER_FIELD)
        ideal_workers = base_ideal
        if critically_overstocked:
            ideal_workers = 1   # skeleton crew — just keep the hacienda alive
        elif gentle_overstock:
            # Shed 1 worker per turn while stockpile pressure persists
            ideal_workers = max(1, self.workers - 1)
        else:
            # ── Labour-surplus surge ──────────────────────────────────────
            # When the town has a large pool of idle workers, the hacienda can
            # absorb extra peones — increasing output to meet growing demand.
            pool      = town.labour_pool
            available = town.available_workers()
            if pool > 0:
                unemployed_frac = available / pool
                if unemployed_frac > config.FARM_LABOUR_SURPLUS_THRESHOLD:
                    surge_cap = int(self.land * config.FARM_LABOUR_SURGE_CAP)
                    ideal_workers = min(surge_cap, base_ideal + max(1, int(
                        (unemployed_frac - config.FARM_LABOUR_SURPLUS_THRESHOLD) * pool * 0.05
                    )))

        upkeep_needed = ideal_workers * config.WORKER_UPKEEP * config.HIRE_SUSTAINABILITY_TURNS
        if self.gold < upkeep_needed:
            ideal_workers = max(1, int(
                self.gold / (config.WORKER_UPKEEP * config.HIRE_SUSTAINABILITY_TURNS)
            ))

        diff = ideal_workers - self.workers
        if diff > 0:
            available = town.available_workers()
            can_hire  = min(diff, available)
            if can_hire > 0:
                self.workers       += can_hire
                self._capacity_top  = max(self._capacity_top, self.workers)
                surge_note = " [labour surge]" if ideal_workers > base_ideal else ""
                return f"Farm: hired {can_hire} seasonal workers (total {self.workers}).{surge_note}"
            return "Farm: wanted workers — none available in town."
        if diff < 0:
            self.workers = max(0, self.workers + diff)
            if critically_overstocked:
                reason = f" [nosale ×{self._nosale_streak}]"
            elif gentle_overstock:
                reason = f" [overstock ×{self._overstock_streak} turns]"
            else:
                reason = ""
            return f"Farm: released {abs(diff)} workers (total {self.workers}).{reason}"
        return f"Farm: maintained {self.workers} workers."

    # ------------------------------------------------------------------
    # Decision 2: harvest / produce  (Building lifecycle)
    # ------------------------------------------------------------------

    def produce(self) -> str:
        """
        Harvest chain.raw based on land × yield × labour_efficiency × rainfall.
        Adds output directly to owner.inventory (shared pool).
        """
        if self.bankrupt or self.workers == 0:
            return "Farm: no harvest — no workers."

        self._rainfall = min(
            config.RAINFALL_MAX,
            max(
                config.RAINFALL_MIN,
                self._rng.gauss(config.RAINFALL_MEAN, config.RAINFALL_STD),
            ),
        )

        raw           = self.chain.raw
        ideal_workers = max(1, self.land * config.WORKERS_PER_FIELD)
        labour_eff    = min(1.0, self.workers / ideal_workers)

        prod_mult = (
            config.PLAYER_PRODUCTIVITY_MULT
            if getattr(self, "is_player_owned", False)
            else config.NPC_PRODUCTIVITY_MULT
        )
        self.skill_tick(self.workers > 0)
        crop_out = (
            self.land
            * self._yield_per_field
            * labour_eff
            * self._rainfall
            * prod_mult
            * self.skill_mult()
            * _obras.output_factor(self)      # condition: razed 0, damaged REBUILD_DAMAGED_OUTPUT
        )
        crop_out = max(0.0, round(crop_out, 1))

        self.inventory[raw]             = self.inventory.get(raw, 0.0) + crop_out
        self.production_this_turn[raw]  = crop_out

        rain_label = (
            "drought"   if self._rainfall < 0.5 else
            "poor"      if self._rainfall < 0.8 else
            "good"      if self._rainfall < 1.2 else
            "excellent"
        )
        if crop_out > 0:
            return (
                f"Farm: harvested {crop_out:.1f} {raw} "
                f"[rain={self._rainfall:.2f} {rain_label}]."
            )
        return f"Farm: harvest failed — rainfall {self._rainfall:.2f} ({rain_label})."

    # ------------------------------------------------------------------
    # Decision 3: pricing  (Building lifecycle)
    # ------------------------------------------------------------------

    def decide_pricing(self, market: "Market", peers: list) -> str:
        """
        Compute ask price for chain.raw and store in self.ask_prices.
        Uses a damped blend of base price and market signal.
        Patient owners (low β) hold for better prices; impatient sell fast.
        """
        if self.bankrupt:
            return ""

        raw        = self.chain.raw
        beta       = self.owner.profile.beta   # type: ignore[union-attr]
        qty        = self.inventory.get(raw, 0.0)

        if qty <= 0:
            self._hold_turns[raw] = 0
            return ""

        market_price = market.get_price(raw)
        base_price   = BASE_PRICES[raw]
        hold_turns   = self._hold_turns.get(raw, 0)
        sold_prev    = self.sold_last_turn.get(raw, 0.0)
        force_sell   = hold_turns >= config.FARMER_MAX_HOLD_TURNS
        ceil_attr    = self.chain.price_ceil_mult

        if force_sell:
            ask = max(base_price * 0.50, base_price)
        else:
            damped_anchor = base_price + 0.50 * max(0.0, market_price - base_price)
            max_ask       = base_price * ceil_attr

            if sold_prev == 0 and hold_turns > 0:
                ask = base_price * (0.90 - hold_turns * 0.03)
            elif sold_prev > 0:
                ask = damped_anchor * (1.0 + (1.0 - beta) * 0.15)
            else:
                ask = base_price

            ask = min(ask, max_ask)
            ask = max(base_price * config.PRICE_FLOOR_MULT, ask)

            patience_mult = 1.0 - (beta * 0.30)
            price_floor   = base_price * config.FARMER_PRICE_FLOOR_MULT * patience_mult
            if ask < price_floor and not force_sell:
                self._hold_turns[raw] = hold_turns + 1
                return "Farm: holding harvest — price below threshold."

        self.ask_prices[raw] = round(max(base_price * 0.40, ask), 2)
        return f"Farm: priced {raw} @ {self.ask_prices[raw]:.2f} PoE."

    # ------------------------------------------------------------------
    # Decision 4: post sell orders  (Building lifecycle)
    # ------------------------------------------------------------------

    def post_sell_orders(self, market: "Market") -> str:
        """
        Post sell offer for chain.raw using the price set in decide_pricing.
        Orders are registered under the owning Casa's id.
        """
        if self.bankrupt:
            return ""

        raw = self.chain.raw
        qty = self.inventory.get(raw, 0.0)
        if qty <= 0:
            return ""

        # Player price override takes priority over NPC-computed ask price
        if raw in self.player_price_targets:
            ask = self.player_price_targets[raw]
        else:
            ask = self.ask_prices.get(raw, BASE_PRICES[raw])

        # Impatient sellers (high β) sell full lot; patient hold a buffer.
        beta     = self.owner.profile.beta   # type: ignore[union-attr]
        sell_qty = qty if (
            self.player_price_targets or  # player-managed: always sell full lot
            self._hold_turns.get(raw, 0) >= config.FARMER_MAX_HOLD_TURNS
            or beta > 0.6
        ) else max(1.0, qty * 0.75)

        market.post_sell_order(self.owner.id, raw, sell_qty, ask)
        self._hold_turns[raw] = 0
        return f"Farm: selling {sell_qty:.1f}×{raw}@{ask:.2f} PoE."

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------


    def snapshot(self) -> dict:
        base = super().snapshot()
        base.update({
            "land":              self.land,
            "yield_per_field":   round(self._yield_per_field, 3),
            "rainfall":          round(self._rainfall, 2),
            "grow_lock":         self._grow_lock,
            "nosale_streak":     self._nosale_streak,
            "overstock_streak":  self._overstock_streak,
        })
        return base

    def __repr__(self) -> str:
        chain_name = self.chain.name if self.chain else "?"
        owner_name = self.owner.name if self.owner else "unowned"
        return (
            f"Farm({owner_name!r}[{chain_name}], land={self.land}, "
            f"workers={self.workers}/{self._capacity_top})"
        )
