# -*- coding: utf-8 -*-
"""
c1600/buildings/mill.py  —  Cartagena | Mill Building (Stage 2)
=================================================================
A cloth-processing mill (or sugar-house, tobacco press, cacao grinder)
owned by an Industrial Casa.

Consumes chain.raw → produces chain.intermediate.
All gold accounting and inventory flow through the owning Casa.

Lifecycle (called by Casa.decide_turn each turn)
────────────────────────────────────────────────
  desired_purchase(resource)   → how much raw to buy (queried by Casa)
  decide_hiring(town)          → hire/fire workers based on demand signal
  produce()                    → spin raw → intermediate; invest capital
  decide_pricing(mkt, peers)   → price intermediate on cost + market ref
  post_sell_orders(market)     → post intermediate to market
  pay_upkeep()                 → inherited (workers × WORKER_UPKEEP)
  pay_overhead()               → MILL_OVERHEAD_PER_TURN (override)

Migration notes (from agents/mill.py)
──────────────────────────────────────
  self.inventory                   → self.owner.inventory  (Building property)
  self.gold                        → self.owner.gold       (Building property)
  self.bankrupt                    → self.owner.bankrupt   (Building property)
  self.sold_last_turn              → self.owner.sold_last_turn  (Building property)
  self.profile.*                   → self.owner.profile.*
  self.capital_efficiency (prop)   → self.capital_efficiency() (method in base)
  self.capital += ...; self.gold   → self.invest_capital()  +  self._deduct()
  self.capital *= (1-deprec)       → self.depreciate_capital()
  market.post_sell_order(self.id)  → market.post_sell_order(self.owner.id)
  p.id != self.id  (peer compare)  → p is not self
"""

from __future__ import annotations

import math
from typing import TYPE_CHECKING, List

from c1600.sim import config
from c1600.systems import obras as _obras
from c1600.sim.resources import BASE_PRICES, RECIPES, CommodityChain, TEXTILES_CHAIN
from c1600.buildings.base import Building, note_out

if TYPE_CHECKING:
    from c1600.systems.market import Market
    from c1600.systems.town import Town


class Mill(Building):
    """
    Stage-2 processor building.

    Production pipeline example (textiles chain):
        raw_cotton × 2  →  cloth × 1

    The chain parameter makes the same class work for all four commodity
    chains without code changes:
        textiles : raw_cotton  → cloth
        spirits  : sugar_cane  → molasses
        tobacco  : tobacco_leaf → cured_tobacco
        cacao    : cacao_beans  → cacao_paste
    """

    building_type:     str   = "mill"
    construction_cost: float = config.MILL_CONSTRUCTION_COST

    # Back-pressure threshold: if intermediate stock exceeds this many turns
    # of theoretical output, stop buying raw until finisher takes some output.
    _BACKPRESSURE_TURNS: int = 4

    def __init__(
        self,
        chain:             CommodityChain = None,
        workers:           int            = 0,
        capital:           float          = 0.0,
        construction_cost: float          = None,
    ) -> None:
        super().__init__(
            chain=chain or TEXTILES_CHAIN,
            workers=workers,
            capital=capital,
            construction_cost=construction_cost,
        )

        # Capacity ceiling starts at max_workers from owner profile;
        # before owner is set, fall back to current workers floor.
        # (Casa.add_building() may adjust this after attaching the owner.)
        self._sold_out_streak: int = 0
        self._idle_streak:     int = 0

    # ------------------------------------------------------------------
    # Overhead  (override base stub)
    # ------------------------------------------------------------------

    def pay_overhead(self) -> str:
        cost = config.MILL_OVERHEAD_PER_TURN
        if cost > 0 and not self.bankrupt:
            self._deduct(cost, "mill overhead")
            return f"Mill overhead: {cost:.1f} PoE."
        return ""

    # ------------------------------------------------------------------
    # Purchase signal  (queried by Casa.desired_purchase)
    # ------------------------------------------------------------------

    def desired_purchase(self, resource: str) -> float:
        """
        How much of `resource` this mill wants to buy this turn.
        Returns demand for:
          - chain.raw  : primary production input
          - "tools"    : capital good for efficiency bonus (see base.tools_efficiency)
        Returns 0 for anything else, or when back-pressure guard fires.
        """
        if self.bankrupt:
            return 0.0

        # ── Tools demand (capital good) ──────────────────────────────────
        # Player-owned buildings do NOT auto-buy tools — player supplies them
        # manually via Almacén transfers.
        if resource == "tools":
            return 0.0 if self.is_player_owned else self._desired_tools()

        raw = self.chain.raw
        if resource != raw:
            return 0.0

        _order = self.player_input_orders.get(resource)
        if _order is not None:          # an order in force replaces the house rule
            return max(0.0, float(_order.get("stock", 0.0)) - self.inventory.get(resource, 0.0))

        inter  = self.chain.intermediate
        recipe = RECIPES[inter]
        max_w  = self._capacity_top
        batches  = int(min(self.workers, max_w) * config.STAPLE_LABOUR_MULT.get(inter, 1.0)) // max(1, recipe["workers"])
        per_turn = max(recipe["inputs"][raw], batches * recipe["inputs"][raw])
        held     = self.inventory.get(raw, 0.0)
        desired  = per_turn * config.MILL_DESIRED_INVENTORY_TURNS

        # ── Back-pressure guard ─────────────────────────────────────────
        inter_held = self.inventory.get(inter, 0.0)
        inter_cap  = batches * recipe["output_qty"] * self._BACKPRESSURE_TURNS
        if inter_held > inter_cap and inter_cap > 0:
            return 0.0    # stomach full — wait for finisher

        return max(0.0, desired - held)

    # ------------------------------------------------------------------
    # Decision 1: hiring
    # ------------------------------------------------------------------

    def decide_hiring(self, town: "Town") -> str:
        if self.bankrupt:
            return "Mill BANKRUPT — no hiring."

        # ── Player override: lock workers to player-set target ────────────
        if self.player_worker_target is not None:
            # A fixed head-count must not freeze the building's size: selling out
            # still earns room to grow, exactly as it does under the rules.
            # (Before Dec 2026 an ordered house was stuck at its starting capacity.)
            _out = self.chain.intermediate
            if any(v > 0 for v in self.sold_last_turn.values()) and self.inventory.get(_out, 0) <= self.sold_out_line():
                self._sold_out_streak += 1
                if self._sold_out_streak >= config.CAPACITY_EXPAND_STREAK:
                    self._capacity_top = min(self._capacity_top + config.CAPACITY_EXPAND_STEP,
                                             self.hands_ceiling(_out))
                    self._sold_out_streak = 0
            else:
                self._sold_out_streak = 0
            target = min(self.player_worker_target, int(self._capacity_top))
            self.workers = target
            return f"Mill: trabajadores fijados por jugador → {self.workers}."

        reserve = getattr(self.owner.profile, "reserve_gold", 200.0)

        labour_pool = getattr(town, "labour_pool", town.population)
        employed    = labour_pool - town.available_workers()
        utilisation = employed / max(1, labour_pool)
        effective_upkeep = (
            config.WORKER_UPKEEP
            * (1.0 + utilisation * config.LABOUR_SCARCITY_FACTOR)
        )

        inter     = self.chain.intermediate
        any_sold  = any(v > 0 for v in self.sold_last_turn.values())
        any_inter = self.inventory.get(inter, 0) > self.sold_out_line()

        if any_sold and not any_inter:
            self._sold_out_streak += 1
            self._idle_streak      = 0
        elif not any_sold and any_inter:
            self._idle_streak      += 1
            self._sold_out_streak   = 0
        else:
            self._sold_out_streak = max(0, self._sold_out_streak - 1)
            self._idle_streak     = max(0, self._idle_streak - 1)

        # Dynamic capacity ceiling: expand on sold-out streaks, contract on idle
        if self._sold_out_streak >= config.CAPACITY_EXPAND_STREAK:
            self._capacity_top = min(
                self._capacity_top + config.CAPACITY_EXPAND_STEP,
                self.hands_ceiling(inter),
            )
            self._sold_out_streak = 0

        if self._idle_streak >= config.CAPACITY_CONTRACT_STREAK:
            base_cap = getattr(self.owner.profile, "max_workers", self._capacity_top)
            self._capacity_top = max(
                base_cap,
                self._capacity_top - config.CAPACITY_EXPAND_STEP,
            )
            self._idle_streak = 0

        # Gold-stress scaling
        ideal     = self._capacity_top
        in_demand = self._sold_out_streak > 0   # relax hard cut when goods are scarce
        if self.gold < reserve * 1.5:
            ideal = max(2, int(self._capacity_top * 0.6))
        if self.gold < reserve:
            if in_demand:
                # Demand pressure: soften floor to 60% instead of 30%
                ideal = max(2, int(self._capacity_top * 0.6))
            else:
                ideal = max(1, int(self._capacity_top * 0.3))

        # Recovery after gold stress: snap back if now healthy and understaffed
        if (
            self.gold >= reserve * config.REENTRY_GOLD_MULT
            and self.workers < ideal // 2
        ):
            ideal = self._capacity_top

        ideal = self.staffing_cap(self.chain.intermediate, ideal)     # unsold stock and inputs in hand (config.STAFF_GLUT_TURNS)
        diff = ideal - self.workers
        _laid_off = self.lay_off_idle(ideal, "Mill")              # idle hands go at once (config.IDLE_HANDS_GO_AT_ONCE)
        if _laid_off:
            return _laid_off

        # ── Hire-lock guard ─────────────────────────────────────────────
        if self._hire_lock > 0:
            self._hire_lock -= 1
            return (
                f"Mill: maintained {self.workers} workers "
                f"(cap {self._capacity_top}; locked {self._hire_lock}t)."
            )

        if diff > 0:
            available  = town.available_workers()
            can_hire   = min(diff, available, config.MAX_WORKER_CHANGE_PER_TURN)
            affordable = int(
                self.gold / (effective_upkeep * config.HIRE_SUSTAINABILITY_TURNS)
            )
            can_hire = min(can_hire, max(0, affordable))
            if can_hire > 0:
                self.workers    += can_hire
                self._hire_lock  = config.WORKER_COMMIT_TURNS
                return (
                    f"Mill: hired {can_hire} workers "
                    f"(total {self.workers}; cap {self._capacity_top}; "
                    f"wage {effective_upkeep:.2f} PoE)."
                )
            reason = (
                "none available"
                if available == 0
                else f"unaffordable @ {effective_upkeep:.2f}/w"
            )
            return f"Mill: wanted {diff} workers — {reason}."

        if diff < 0:
            fire_n       = min(abs(diff), config.MAX_WORKER_CHANGE_PER_TURN)
            self.workers = max(0, self.workers - fire_n)
            self._hire_lock = config.WORKER_COMMIT_TURNS
            return (
                f"Mill: dismissed {fire_n} workers "
                f"(total {self.workers}; cap {self._capacity_top})."
            )

        return f"Mill: maintained {self.workers} workers (cap {self._capacity_top})."

    # ------------------------------------------------------------------
    # Capital investment helper
    # ------------------------------------------------------------------

    def _maybe_invest(self) -> str:
        """
        Trigger capital investment when the mill has been consistently
        sold-out and has surplus gold above the reserve threshold.
        Delegates the actual deduct/credit to Building.invest_capital().
        """
        if self._sold_out_streak < config.CAPITAL_INVEST_STREAK:
            return ""
        invested = self.invest_capital()      # uses base: checks surplus, calls _deduct
        if invested < 1.0:
            return ""
        eff = self.capital_efficiency()
        return (
            f"Mill: invested {invested:.0f} PoE in capital "
            f"(total {self.capital:.0f} PoE, ×{eff:.2f})."
        )

    # ------------------------------------------------------------------
    # Decision 2: production
    # ------------------------------------------------------------------

    def produce(self) -> str:
        if self.bankrupt or self.workers == 0:
            return "Mill: no production."

        invest_log = self._maybe_invest()
        self.depreciate_capital()

        efficiency = self.capital_efficiency()
        self.production_this_turn = {}

        raw   = self.chain.raw
        inter = self.chain.intermediate
        recipe    = RECIPES[inter]
        batches_w = int(self.workers * config.STAPLE_LABOUR_MULT.get(inter, 1.0)) // max(1, recipe["workers"])
        rc_have   = self.inventory.get(raw, 0.0)
        rc_per    = recipe["inputs"][raw]
        batches   = min(batches_w, int(rc_have / rc_per))

        # ── Tools efficiency bonus (consumes tools as side-effect) ───────
        # Called with batches so wear is proportional to actual production.
        tools_eff  = self.tools_efficiency(batches)
        prod_mult  = (
            config.PLAYER_PRODUCTIVITY_MULT
            if getattr(self, "is_player_owned", False)
            else config.NPC_PRODUCTIVITY_MULT
        )
        self.skill_tick(batches > 0)
        total_eff  = efficiency * tools_eff * prod_mult * self.skill_mult() * _obras.output_factor(self)

        inter_made = int(batches * recipe["output_qty"] * total_eff)
        self.inventory[raw]   = max(0.0, rc_have - batches * rc_per)
        note_out(self.owner, raw, min(rc_have, batches * rc_per))      # its inputs, used: what its house's works took (sell_cap)
        self.inventory[inter] = self.inventory.get(inter, 0.0) + inter_made

        if inter_made > 0:
            self.production_this_turn[inter] = inter_made
            k_tag = (
                f" [K={self.capital:.0f}PoE ×{efficiency:.2f}]"
                if self.capital > 0 else ""
            )
            t_tag = (
                f" [tools×{tools_eff:.2f}]"
                if tools_eff > 1.001 else ""
            )
            result = f"Mill: produced {inter_made:.0f} {inter}.{k_tag}{t_tag}"
            if invest_log:
                result += f"  {invest_log}"
            return result

        if batches_w == 0 and rc_have >= rc_per:          # the input is there, the hands are not (TRACE 2026-12-04)
            base_msg = f"Mill idle — needs {recipe['workers']} workers for a batch (has {self.workers}); {rc_have:.0f} {raw} on hand."
        else:
            base_msg = f"Mill idle — insufficient {raw}."
        return f"{base_msg}  {invest_log}".strip() if invest_log else base_msg

    # ------------------------------------------------------------------
    # Decision 3: pricing
    # ------------------------------------------------------------------

    def decide_pricing(self, market: "Market", peers: list) -> str:
        if self.bankrupt:
            return ""

        markup = getattr(self.owner.profile, "price_markup",      0.20)
        agg    = getattr(self.owner.profile, "price_aggression",  0.50)

        raw   = self.chain.raw
        inter = self.chain.intermediate
        recipe      = RECIPES[inter]
        units       = max(
            1.0,
            self.production_this_turn.get(inter, self.inventory.get(inter, 1.0))
        )
        worker_cost = (self.workers * config.WORKER_UPKEEP) / units
        input_cost  = market.get_price(raw) * recipe["inputs"][raw]
        raw_cost    = input_cost / recipe["output_qty"]
        cost_basis  = raw_cost + worker_cost
        cost_plus   = cost_basis * (1.0 + markup)

        # Peer price reference: cheapest competitor with stock
        peer_prices = [
            p.ask_prices.get(inter, BASE_PRICES[inter])
            for p in peers
            if isinstance(p, Mill)
            and p.chain.intermediate == inter   # same chain
            and p is not self                   # exclude self (building identity)
            and not p.bankrupt
            and p.inventory.get(inter, 0.0) > 0
        ]
        market_ref = min(peer_prices) if peer_prices else market.get_price(inter)

        sold = self.sold_last_turn.get(inter, 0.0)
        inv  = self.inventory.get(inter, 0.0)

        if sold == 0 and inv > 0:
            clearance_adj = 0.95
        elif sold > 0 and inv <= 1:
            clearance_adj = 1.06
        elif sold > 0:
            clearance_adj = 1.02
        else:
            clearance_adj = 1.00

        patience_bonus = 1.0 + (agg - 0.5) * 0.04
        target = agg * cost_plus * patience_bonus + (1.0 - agg) * (market_ref * 0.97)
        target = target * clearance_adj
        target = max(cost_basis * 1.05, target)

        self.ask_prices[inter] = round(target, 2)
        return f"Mill: priced {inter}@{self.ask_prices[inter]:.2f} PoE."

    # ------------------------------------------------------------------
    # Decision 4: post sell orders
    # ------------------------------------------------------------------

    def post_sell_orders(self, market: "Market") -> str:
        if self.bankrupt:
            return ""

        inter    = self.chain.intermediate
        target   = getattr(self.owner.profile, "target_inventory", 5)
        qty      = self.inventory.get(inter, 0.0)
        if qty <= 0:
            return f"Mill: no {inter} to sell."

        sell_qty = qty - target if qty > target else qty * 0.5
        sell_qty = max(1.0, math.floor(sell_qty))

        # Player price override takes priority over NPC-computed ask price
        if inter in self.player_price_targets:
            ask = self.player_price_targets[inter]
            sell_qty = qty  # player-managed: sell full lot
        else:
            ask = self.ask_prices.get(inter, BASE_PRICES[inter])

        market.post_sell_order(self.owner.id, inter, sell_qty, ask)
        return f"Mill: posted {sell_qty:.0f}×{inter}@{ask:.2f} PoE."

    # ------------------------------------------------------------------
    # Snapshot
    # ------------------------------------------------------------------


    def snapshot(self) -> dict:
        base = super().snapshot()
        base.update({
            "sold_out_streak": self._sold_out_streak,
            "idle_streak":     self._idle_streak,
            "raw_good":        self.chain.raw          if self.chain else None,
            "inter_good":      self.chain.intermediate if self.chain else None,
        })
        return base

    def __repr__(self) -> str:
        chain_name = self.chain.name if self.chain else "?"
        owner_name = self.owner.name if self.owner else "unowned"
        return (
            f"Mill({owner_name!r}[{chain_name}], "
            f"workers={self.workers}/{self._capacity_top})"
        )
