# -*- coding: utf-8 -*-
"""
c1600/sim/income_steps.py  --  the season's money, part of SimEngine
=====================================================================
The taxes into the Governor's treasury (10b), the wages every solvent house pays (11), and the strata's income (11a):
the bodegas' dockworkers and clerks, the ransom, the owners' draws on their houses' profit, the town's income.

SimEngine takes these from IncomeSteps, a base class: they were moved out of engine.py on 2026-12-23, their lines as
they were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20).
"""
from __future__ import annotations

from c1600.sim import config
from c1600.sim import ledger
from c1600.systems import agua as _agua
from c1600.systems import rescate as _rescate


class IncomeSteps:
    def _owner_draws(self, solvent_agents: list, gold_at_start: dict) -> None:
        """Owner households draw their share of each profitable house's profit from that house (it used to be
        credited without being debited). Profit = gold actually gained this turn (input purchases are not in
        cost_this_turn, so revenue − cost would overstate it). With config.OWNER_DRAW_CARRIES_LOSSES a house's
        losing turns are carried forward: its owner draws only on gains past what it lost before (the study of why
        houses fail, 2026-12-18), so a house whose income comes in lumps is not drawn down on every good turn."""
        carry_on = bool(getattr(config, "OWNER_DRAW_CARRIES_LOSSES", False))
        for _a in solvent_agents:
            _profit = _a.gold - gold_at_start.get(_a.id, _a.gold)
            if carry_on:
                carry = float(getattr(_a, "draw_loss_carry", 0.0))
                if _profit <= 0:
                    _a.draw_loss_carry = carry - _profit
                    continue
                _a.draw_loss_carry = max(0.0, carry - _profit)
                _profit -= min(_profit, carry)
            if _profit > 0:
                _draw = min(_profit * _agua.profit_draw_frac(_a), max(0.0, _a.gold))
                _a.gold -= _draw
                ledger.household("high", _draw, "house profits")

    def _fund_the_treasury(self, turn_log: dict) -> None:
        """Step 10b: the alcabala and the almojarifazgo into the Governor's treasury; the reserve's sales paid to it."""
        # ── 10b. Fund Governor treasury: alcabala + almojarifazgo ──────
        # Alcabala (sales tax) accumulated during market.clear().
        tax_history = self.town.tax_history
        tax_prev_cumulative = tax_history[-1] if tax_history else 0.0
        tax_this_turn = self.town.tax_collected - tax_prev_cumulative
        if tax_this_turn > 0:
            treasury_log = self.governor.fund_treasury(tax_this_turn)
            turn_log["events"].append({"name": "CROWN", "description": treasury_log})

        # Almojarifazgo (import tariff customs) collected in market.tariff_revenue.
        tariff_total = sum(self.market.tariff_revenue.values())
        self.governor.customs_revenue_this_turn = tariff_total
        if tariff_total > 0:
            self.governor.treasury += tariff_total
            goods_list = ", ".join(
                f"{g}:{v:.1f}" for g, v in self.market.tariff_revenue.items()
            )
            turn_log["events"].append({
                "name": "CROWN",
                "description": (
                    f"Almojarifazgo: +{tariff_total:.1f} PoE arancel "
                    f"({goods_list}) → tesoro {self.governor.treasury:.1f} PoE."
                ),
            })
        else:
            self.governor.customs_revenue_this_turn = 0.0

        self.town.pay_crown_sales(self.governor, turn_log)   # reserve stock the treasury paid for: its money

    def _pay_workers(self, turn_log: dict, solvent_agents: list) -> None:
        """Step 11: every solvent house pays its workers."""
        # ── 11. Pay workers ────────────────────────────────────────────
        for agent in solvent_agents:
            pw_msg = agent.pay_workers()
            if pw_msg:
                existing = turn_log["agent_actions"].get(agent.name, [])
                turn_log["agent_actions"][agent.name] = existing + [pw_msg]

    def _strata_income(self, t: int, turn_log: dict, solvent_agents: list, _gold_at_start: dict) -> None:
        """Step 11a: the bodegas' dockworkers and clerks are paid and use paper, the ransom is collected, owners draw, the strata receive the turn's income, overflow goes to the treasury, promotions."""
        # ── 11a. Strata income allocation (Option B circular flow) ────
        # Wages just paid → poor strata pool.
        # Military spend → middle strata pool.
        # Agent profits  → high strata pool.
        # These funds are available for NEXT turn's consumer purchases.
        _wages_paid = sum(
            getattr(a, "workers", 0) * config.WORKER_UPKEEP
            for a in solvent_agents
        )

        # ── Bodega labour wages (Phase 6 — explicit estibadores + escribanos) ──
        # Estibadores (dockworkers, poor strata): base + per-unit-stored, capped.
        # Escribanos  (clerks, middle strata):    base + scaled by dock headcount.
        # Paper consumption: each clerk consumes BODEGA_PAPER_PER_CLERK bundles/turn.
        _bodega_dock_wages  = 0.0
        _bodega_clerk_wages = 0.0
        for bod in self.bodegas:
            if bod.bankrupt:
                continue
            if bod.razed:                  # in ruins (obras.py): no hands, no clerks, no wages, no paper
                bod.dock_workers = bod.clerk_count = 0
                bod.labour_cost = bod.paper_needed = 0.0
                continue
            used = bod.capacity_used

            # ── Compute headcounts (reuse pre-compute helper) ────────────
            n_dock, n_clerk = self._bodega_headcounts(used)

            # Store on building for UI snapshot
            bod.dock_workers = n_dock
            bod.clerk_count  = n_clerk

            if bod.owner is None:
                bod.labour_cost = 0.0
                continue

            # ── Estibadores wages (poor strata income) ──────────────────
            dock_wage  = n_dock * config.WORKER_UPKEEP
            if bod.owner.gold >= dock_wage:
                bod.owner.gold           -= dock_wage
                bod.owner.cost_this_turn += dock_wage
                _bodega_dock_wages       += dock_wage
                ledger.household(config.PAY_STRATUM["dock_wages"], dock_wage, "wages")
            elif bod.owner.gold > 0:
                partial = bod.owner.gold
                bod.owner.cost_this_turn += partial
                bod.owner.gold            = 0.0
                _bodega_dock_wages       += partial
                ledger.household(config.PAY_STRATUM["dock_wages"], partial, "wages")
                dock_wage = partial

            # ── Escribanos wages (middle strata income) ──────────────────
            clerk_wage = n_clerk * config.WORKER_UPKEEP * config.BODEGA_CLERK_WAGE_MULT
            if bod.owner.gold >= clerk_wage:
                bod.owner.gold           -= clerk_wage
                bod.owner.cost_this_turn += clerk_wage
                _bodega_clerk_wages      += clerk_wage
                ledger.household(config.PAY_STRATUM["clerk_wages"], clerk_wage, "wages")
            elif bod.owner.gold > 0:
                partial = bod.owner.gold
                bod.owner.cost_this_turn += partial
                bod.owner.gold            = 0.0
                _bodega_clerk_wages      += partial
                ledger.household(config.PAY_STRATUM["clerk_wages"], partial, "wages")
                clerk_wage = partial

            bod.labour_cost = round(dock_wage + clerk_wage, 2)

            # ── Paper bundle consumption by escribanos ───────────────────
            paper_needed      = n_clerk * config.BODEGA_PAPER_PER_CLERK
            bod.paper_needed  = round(paper_needed, 2)   # refresh in case it changed
            paper_have        = bod.owner.inventory.get("paper_bundle", 0.0)
            paper_used        = min(paper_needed, paper_have)
            if paper_used > 0:
                bod.owner.inventory["paper_bundle"] = max(0.0, paper_have - paper_used)
                # Log as synthetic trade so Libro de Mercado Cons.Fáb. sees it
                paper_price = round(self.market.get_price("paper_bundle") or 0.0, 2)
                turn_log["trades"].append({
                    "resource": "paper_bundle",
                    "qty":      round(paper_used, 2),
                    "price":    paper_price,
                    "buyer":    bod.owner.name,
                    "seller":   "STOCK",
                    "tax":      0.0,
                })

        _wages_paid += _bodega_dock_wages + _bodega_clerk_wages
        _agent_profits = sum(
            max(0.0,
                getattr(a, "revenue_this_turn", 0.0)
                - getattr(a, "cost_this_turn",  0.0))
            for a in solvent_agents
        )
        _military_spend = (
            getattr(self.governor, "guards_spend",  0.0)
            + getattr(self.governor, "patrols_spend", 0.0)
        )
        # The ransom of 1586 (rescate.py): a debt is paid from the turn's gain before a dividend.
        if getattr(self, "rescate", None) is not None:
            _rescate.collect(self, t, _gold_at_start, turn_log)
        self._owner_draws(solvent_agents, _gold_at_start)      # owner households draw from each house's gain
        _employed = (
            sum(getattr(a, "workers", 0) for a in solvent_agents)
            + sum(getattr(b, "dock_workers", 0) + getattr(b, "clerk_count", 0)
                  for b in self.bodegas if not b.bankrupt)
        )
        _strata_overflow = self.town.allocate_strata_income(
            employed = float(_employed),
            paid     = self.ledger.take_pending(),
        )
        # ── Stratum overflow → governor treasury (Reform: saldo reinvestment) ─
        # Excess savings above each stratum's cap are recirculated as productive
        # capital via the governor treasury rather than being discarded.
        # The governor can then deploy this as production subsidies or loans.
        if _strata_overflow > 0.01:
            self.governor.treasury += _strata_overflow
            turn_log["events"].append({
                "name": "STRATA_REINVEST",
                "description": (
                    f"Excedente de ahorro estamental: {_strata_overflow:.1f} PoE "
                    f"→ tesoro (saldo={self.governor.treasury:.0f} PoE)."
                ),
            })

        # ── Stratum promotion events ───────────────────────────────────
        for promo_msg in getattr(self.town, "_last_promotions", []):
            turn_log["events"].append({
                "name": "PROMOTION",
                "description": promo_msg,
            })
