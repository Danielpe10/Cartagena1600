# -*- coding: utf-8 -*-
"""
c1600/sim/bodega_steps.py  --  the bodegas' turn, part of SimEngine
====================================================================
The bodegas' deposits and withdrawals and the stock they hold back (9c), their headcounts and the paper they need
(9d), and the storage and bodega fees (11b, 11c).

SimEngine takes these from BodegaSteps, a base class: they were moved out of engine.py on 2026-12-22, their lines as
they were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20).
"""
from __future__ import annotations

from typing import Any, Dict

from c1600.sim import config
from c1600.systems import agua as _agua
from c1600.houses.casa import Casa


class BodegaSteps:
    @staticmethod
    def _bodega_headcounts(used: float):
        """A bodega's dockworkers and clerks for the stock it holds (steps 9d and 11a)."""
        n_d = int(min(config.BODEGA_DOCK_WORKERS_MAX,
                      max(config.BODEGA_DOCK_WORKERS_BASE,
                          config.BODEGA_DOCK_WORKERS_BASE
                          + used * config.BODEGA_DOCK_WORKERS_PER_UNIT)))
        n_c = int(min(config.BODEGA_CLERK_MAX,
                      max(config.BODEGA_CLERK_BASE,
                          config.BODEGA_CLERK_BASE
                          + n_d * config.BODEGA_CLERK_PER_DOCK_RATIO)))
        return n_d, n_c

    def _bodega_paper_needed(self) -> None:
        """Step 9d: each bodega's paper for its clerks, set before the market so the bodegas' demand counts it."""
        # ── 9d. Pre-compute bodega paper_needed for desired_purchase() ───────
        # Must run before market.clear() so Bodega.desired_purchase("paper_bundle")
        # returns the correct value when the market aggregates agent demands.
        for bod in self.bodegas:
            if not bod.bankrupt and not bod.razed:
                _, n_c = self._bodega_headcounts(bod.capacity_used)
                bod.paper_needed = round(n_c * config.BODEGA_PAPER_PER_CLERK, 2)
            else:
                bod.paper_needed = 0.0

    def _storage_and_bodega_fees(self, turn_log: dict, solvent_agents: list) -> None:
        """Steps 11b and 11c: storage rent on goods held in the open; the bodegas collect their fees and may expand."""
        # ── 11b. Storage overhead for aged open-air inventory ──────────
        # All solvent agents (Casa and Merchant) pay warehouse rent on goods
        # held past the free tier.  Bodega tenant fees are handled separately
        # in step 11c via Bodega.collect_fees().
        for agent in solvent_agents:
            sc_msg = agent.pay_storage_costs()
            if sc_msg:
                existing = turn_log["agent_actions"].get(agent.name, [])
                turn_log["agent_actions"][agent.name] = existing + [sc_msg]

        # ── 11c. Bodega fee collection + upgrade ───────────────────────
        # Bodega Buildings charge tenants and auto-expand when near capacity.
        # Log entries are keyed by owner Casa name (bodega is a building, not an agent).
        _agents_by_id = {a.id: a for a in self.agents}
        for bodega in self.bodegas:
            _owner_key = bodega.owner.name if bodega.owner else "Bodega"
            fee_msg = bodega.collect_fees(_agents_by_id)
            if fee_msg:
                turn_log["agent_actions"].setdefault(_owner_key, []).append(fee_msg)
            upg_msg = bodega.decide_upgrade()
            if upg_msg:
                turn_log["agent_actions"].setdefault(_owner_key, []).append(upg_msg)

    def _process_bodega_deposits(self, solvent_agents: list) -> None:
        """
        Push surplus perishable inventory into available bodegas.

        Called after production phases each turn.  Casas holding more than
        BODEGA_DEPOSIT_EXCESS_TURNS × their per-turn output capacity in
        unsold goods will deposit the excess into the bodega with the most
        free space.

        Mechanics
        ---------
        - Farm-owning Casas: deposit raw crop above threshold (most perishable).
        - Mill-owning Casas: deposit intermediate goods above threshold.
        - Finisher / integrated Casas can sell finished goods to Town every turn
          and don't need warehousing yet (fleet-window timing comes later).
        """
        excess_turns = config.BODEGA_DEPOSIT_EXCESS_TURNS
        self._process_bodega_withdrawals(solvent_agents, excess_turns)

        # Sort by free capacity — prefer the most-available bodega
        available = sorted(
            [b for b in self.bodegas if not b.bankrupt and b.capacity_free >= 1.0],
            key=lambda b: b.capacity_free,
            reverse=True,
        )
        if not available:
            return

        for agent in solvent_agents:
            if not isinstance(agent, Casa):
                continue
            for good, threshold in self._bodega_thresholds(agent, excess_turns).items():
                excess = max(0.0, agent.inventory.get(good, 0.0) - threshold)
                if excess >= 1.0:
                    for bod in available:
                        if bod.deposit(agent.id, agent.name, good, excess, agent.inventory) >= 0.5:
                            break

    @staticmethod
    def _bodega_thresholds(agent: Any, excess_turns: int) -> Dict[str, float]:
        """The stock a house keeps of each good it grows or mills before the rest goes to a Bodega: its buildings'
        turns of yield (farms) or capacity (mills) for that good, summed, with a floor.  One figure per good, used by
        deposits and withdrawals alike, so two buildings of one good never move stock out and back (QA 2026-12-04, F2)."""
        out: Dict[str, float] = {}
        for farm in agent.farms:
            if _agua.keeps_its_stock(farm):       # a cistern's water stays in it: sold, or run off (agua.py; QA 2026-12-17, F1)
                continue
            g = farm.chain.raw
            out[g] = out.get(g, 0.0) + farm.land * farm._yield_per_field * excess_turns
        for g in list(out):
            out[g] = max(config.BODEGA_KEEP_FLOOR_RAW, out[g])
        mills: Dict[str, float] = {}
        for mill in agent.mills:
            g = mill.chain.intermediate
            mills[g] = mills.get(g, 0.0) + mill._capacity_top * excess_turns
        for g, v in mills.items():
            out[g] = max(out.get(g, 0.0), max(config.BODEGA_KEEP_FLOOR_INTERMEDIATE, v))
        return out

    def _process_bodega_withdrawals(self, solvent_agents: list, excess_turns: int) -> None:
        """Stock a house put in a Bodega comes back out when its own stock falls below the deposit threshold, so
        it is offered for sale again (TRACE 2026-12-04: Bodega.withdraw had no caller, and 566 clay, 192 cane
        and 65 leaf sat there for good).  Back up to the threshold only, so nothing goes in and out in one turn.
        Across turns some does: the turn posts its sell orders before deposits and the market clears after them, so
        a harvest that lifts the stock over the threshold goes back in before it can sell (QA 2026-12-04, F1: about a
        quarter of what is withdrawn, at no cost in money; the order of posting, depositing and clearing is the
        older question of sellers' stock, Bruno's)."""
        for agent in solvent_agents:
            if not isinstance(agent, Casa):
                continue
            for good, threshold in self._bodega_thresholds(agent, excess_turns).items():
                room = threshold - agent.inventory.get(good, 0.0)
                for bod in self.bodegas:
                    if room < 1.0:
                        break
                    room -= bod.withdraw(agent.id, good, room, agent.inventory)
