# -*- coding: utf-8 -*-
"""
c1600/sim/credit_steps.py  --  credit, gold put back to work, and chains begun again, part of SimEngine
=======================================================================================================
Loans between houses and their repayment (11e), the gold the bodegas and merchants are made to spend (11d), and the
chains of trade that have died begun again by a new house (12a).

SimEngine takes these from CreditSteps, a base class: they were moved out of engine.py on 2026-12-22, their lines as
they were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20).
"""
from __future__ import annotations

from typing import List, Optional

from c1600.sim import config
from c1600.sim import ledger
from c1600.systems import politics as _politics
from c1600.systems import obras as _obras
from c1600.systems import censos as _censos
from c1600.houses.casa import Casa
from c1600.houses.merchant import Merchant


class CreditSteps:
    # ------------------------------------------------------------------
    # F9: Merchant-driven import helpers
    # ------------------------------------------------------------------

    def _gold_recirculation_step(self, turn: int) -> List[str]:
        """
        Prevent gold hoarding by Bodega Casas and Merchants.

        Each turn, any agent whose gold exceeds a threshold donates a small
        fraction of the surplus to the governor's housing build fund.  This
        models wealthy merchant families investing in civic real estate —
        historically common in colonial Cartagena.

        Additionally, Merchants may spend on crew expansion once gold crosses
        MERCHANT_INVEST_THRESHOLD, increasing their cargo capacity.
        """
        msgs: List[str] = []

        for agent in self.agents:
            if getattr(agent, "bankrupt", False):
                continue

            # ── Bodega Casa reinvestment ────────────────────────────────────
            # 60% → governor.treasury (operational: guards, health, services)
            # 40% → housing_build_fund (capacity expansion)
            if isinstance(agent, Casa) and agent.bodegas_owned:
                surplus = agent.gold - config.BODEGA_INVEST_THRESHOLD
                if surplus > 50.0:
                    donate = round(surplus * config.BODEGA_INVEST_RATE, 1)
                    agent.gold           -= donate
                    agent.cost_this_turn += donate
                    _hf_before  = self.governor.housing_build_fund
                    _hf_add     = round(donate * 0.40, 1)
                    _hf_after   = min(_hf_before + _hf_add, config.GOV_HOUSING_FUND_MAX)
                    _hf_overflow = (_hf_before + _hf_add) - _hf_after
                    self.governor.treasury           += donate - (_hf_after - _hf_before)   # the rest, to the cent: nothing is lost
                    self.governor.housing_build_fund  = _hf_after
                    msgs.append(
                        f"{agent.name} invirtió {donate:.1f} PoE "
                        f"(tesoro+{donate - (_hf_after - _hf_before):.0f}, vivienda+{_hf_after - _hf_before:.0f}) "
                        f"[excedente={surplus:.0f} PoE]."
                    )

            # ── Merchant reinvestment ───────────────────────────────────────
            elif isinstance(agent, Merchant):
                surplus = agent.gold - config.MERCHANT_INVEST_THRESHOLD
                if surplus > 100.0:
                    # Option 1: crew upgrade if under cap
                    crew = getattr(agent, "crew_size", 0)
                    if (crew < config.MERCHANT_MAX_CREW
                            and agent.gold >= config.MERCHANT_INVEST_THRESHOLD
                                              + config.MERCHANT_CREW_UPGRADE_COST):
                        agent.gold           -= config.MERCHANT_CREW_UPGRADE_COST
                        ledger.household(config.PAY_STRATUM["crew"], config.MERCHANT_CREW_UPGRADE_COST, "crew hire")
                        agent.cost_this_turn += config.MERCHANT_CREW_UPGRADE_COST
                        agent.crew_size       = crew + 1
                        msgs.append(
                            f"{agent.name} amplió tripulación a {agent.crew_size} "
                            f"(costo {config.MERCHANT_CREW_UPGRADE_COST:.0f} PoE)."
                        )
                    else:
                        # Option 2: split between treasury and housing
                        donate = round(surplus * config.MERCHANT_INVEST_RATE, 1)
                        agent.gold                       -= donate
                        agent.cost_this_turn             += donate
                        _hf_before   = self.governor.housing_build_fund
                        _hf_add      = round(donate * 0.30, 1)
                        _hf_after    = min(_hf_before + _hf_add, config.GOV_HOUSING_FUND_MAX)
                        _hf_overflow = (_hf_before + _hf_add) - _hf_after
                        self.governor.treasury           += donate - (_hf_after - _hf_before)   # the rest, to the cent: nothing is lost
                        self.governor.housing_build_fund  = _hf_after
                        msgs.append(
                            f"{agent.name} donó {donate:.1f} PoE "
                            f"(tesoro+{donate - (_hf_after - _hf_before):.0f}, vivienda+{_hf_after - _hf_before:.0f})."
                        )

        return msgs

    def _credit_step(self, turn: int, turn_log: Optional[dict] = None) -> List[str]:
        try:
            return self._credit_step_inner(turn)
        finally:
            for a in self.agents:
                a._active_loans = self.politics.view(a.name)
            if turn_log is not None and getattr(self, "censos", None) is not None and _censos.on(self):
                turn_log["events"].extend(dict(e, name="CENSO") for e in self.censos.take_events())
                turn_log["censos"] = self.censos.snapshot(turn)     # the convent's book into the log (censos.py)

    def _credit_step_inner(self, turn: int) -> List[str]:
        """
        Simple inter-agent credit system.

        Agents in financial distress (gold below CREDIT_GOLD_TRIGGER) may
        receive a loan from the wealthiest solvent Bodega Casa or Merchant.

        Loan repayment: each turn a solvent borrower repays
        CREDIT_REPAY_RATE × outstanding_balance, plus CREDIT_INTEREST_RATE
        interest (simple: charged on the principal still owed, E18).

        Loans are stored on the borrower as _active_loans (list of dicts).
        """
        from c1600.orders import agent_actions as _aa
        msgs: List[str] = _aa.censo_collect(self, turn)    # the convent first: remates, interest, seizures, rule orders (censos.py)
        _aa.fiel_turn(self, turn)                          # rule-driven houses before the Fiel Ejecutor: overcharge, bribe (fiel.py)
        if not config.CREDIT_ENABLED:
            return msgs

        # ── Repayment pass (on the debt book: politics.py) ──────────────────
        book = self.politics
        by_name = {a.name: a for a in self.agents}
        msgs += _aa.settle_bankrupt(self, turn)            # a broken house pays what it can; the rest is written off
        for loan in book.open_loans():
            agent = by_name.get(loan["borrower"])
            if agent is None or getattr(agent, "bankrupt", False):
                continue                                   # interest stops on a broken house
            interest = book.accrue(loan) if (loan["kind"] != "fine" and not self.slow_clock_held) else 0.0
            balance = loan["balance"]
            if loan["kind"] == "rule":
                due_now = agent.gold > 20.0
                share = round(balance * config.CREDIT_REPAY_RATE, 2)
            else:                                          # offered loans and fines: paid in full from the due turn
                due_now = (loan["due"] is None or turn >= loan["due"]) and agent.gold > _politics._cfg("LOAN_RESERVE")
                share = balance
            if not due_now:
                continue
            repay = min(share, max(0.0, agent.gold - (20.0 if loan["kind"] == "rule" else _politics._cfg("LOAN_RESERVE"))))
            if repay <= 0:
                continue
            agent.gold -= repay
            if loan["lender"] == _politics.CROWN:
                self.governor.treasury += repay
            else:
                lender = by_name.get(loan["lender"])
                if lender is not None:
                    lender.gold += repay
                else:
                    self.governor.treasury += repay        # a lender gone from the city: the Crown takes it
            book.pay(loan, repay, turn)
            if repay > 0.5:
                msgs.append(
                    f"{agent.name} pagó {repay:.1f} PoE de préstamo "
                    f"(saldo={loan['balance']:.1f} PoE, interés={interest:.1f})."
                )

        # ── New loan issuance ───────────────────────────────────────────────
        # Find the richest available lender
        lender = max(
            (
                a for a in self.agents
                if not getattr(a, "bankrupt", False)
                and a.gold >= config.CREDIT_MIN_LENDER_GOLD
                and (isinstance(a, Merchant) or
                     (isinstance(a, Casa) and a.bodegas_owned))
            ),
            key=lambda a: a.gold,
            default=None,
        )
        if lender is None:
            return msgs

        # ── Loan re-targeting (4.2 Item 4) ─────────────────────────────
        # Detect chains with zero surviving finishers and sort distressed
        # agents so those working dead-finisher chains get credit first.
        from c1600.buildings.workshop import Workshop as _WS
        dead_finisher_chains: set = set()
        chain_finisher_count: dict = {}
        for _a in self.agents:
            if not isinstance(_a, Casa):
                continue
            for _b in _a.buildings:
                if isinstance(_b, _WS) and _b.chain:
                    cname = _b.chain.name
                    if cname not in chain_finisher_count:
                        chain_finisher_count[cname] = 0
                    if not _a.bankrupt:
                        chain_finisher_count[cname] += 1
        for cname, count in chain_finisher_count.items():
            if count == 0:
                dead_finisher_chains.add(cname)

        def _agent_priority(ag: object) -> int:
            """Lower number = higher loan priority."""
            if not isinstance(ag, Casa):
                return 2
            for _b in ag.buildings:
                if isinstance(_b, _WS) and _b.chain and _b.chain.name in dead_finisher_chains:
                    return 0   # finisher in dead chain → top priority
            return 1           # everyone else

        candidates = sorted(
            (
                a for a in self.agents
                if a is not lender
                and not getattr(a, "bankrupt", False)
                and a.gold <= config.CREDIT_GOLD_TRIGGER
                and sum(ln["balance"] for ln in book.owed_by(a.name, None) if ln["kind"] == "rule")
                    <= config.CREDIT_LOAN_AMOUNT * config.CREDIT_MAX_TRANCHES
            ),
            key=_agent_priority,
        )

        for agent in candidates:
            if lender.gold < config.CREDIT_MIN_LENDER_GOLD + config.CREDIT_LOAN_AMOUNT:
                break   # lender runs low — stop issuing

            amount = config.CREDIT_LOAN_AMOUNT
            lender.gold -= amount
            agent.gold  += amount
            book.lend(turn, lender.name, agent.name, amount, config.CREDIT_INTEREST_RATE, None, "rule", lender.id)
            priority_tag = "[CADENA MUERTA] " if _agent_priority(agent) == 0 else ""
            msgs.append(
                f"CRÉDITO {priority_tag}{lender.name} prestó {amount:.0f} PoE a {agent.name} "
                f"(oro agente={agent.gold + amount:.0f}→{agent.gold:.0f} PoE, "
                f"tasa={config.CREDIT_INTEREST_RATE*100:.0f}%/t)."
            )

        return msgs

    # ------------------------------------------------------------------
    # Agent re-spawn  (4.2 Item 3)
    # ------------------------------------------------------------------

    def _respawn_dead_chains(self, turn: int, turn_log: dict) -> None:
        """
        When ALL finisher agents for a supply-chain are bankrupt, seed a new
        NPC finisher so the production chain can reconstitute.

        Respawn is rate-limited per chain by CHAIN_RESPAWN_COOLDOWN turns.
        The governor pays a CHAIN_RESPAWN_GOV_SUBSIDY from the treasury as a
        seed grant (on top of the agent's own starting capital).
        """
        from c1600.buildings.workshop import Workshop as _WS
        from c1600.buildings.mill import Mill as _ML
        from c1600.buildings.farm import Farm as _FM
        from c1600.houses.casa import Casa as _Casa
        from c1600.houses.profile import make_preset
        from c1600.houses.player import BUILDING_CATALOGUE
        from c1600.sim.resources import COMMODITY_CHAINS

        COOLDOWN = getattr(config, "CHAIN_RESPAWN_COOLDOWN", 8)
        CAPITAL  = getattr(config, "CHAIN_RESPAWN_CAPITAL",  250.0)
        SUBSIDY  = getattr(config, "CHAIN_RESPAWN_GOV_SUBSIDY", 150.0)

        if not hasattr(self, "_respawn_cooldowns"):
            self._respawn_cooldowns: dict = {}

        # Count solvent finishers per chain
        chain_solvent_finishers: dict = {}
        for agent in self.agents:
            if not isinstance(agent, _Casa):
                continue
            # a workshop still under works counts: it is on its way
            for bldg in list(agent.buildings) + [w["_building"] for w in self.obras.pending_new(agent, "workshop")]:
                if isinstance(bldg, _WS) and bldg.chain:
                    cname = bldg.chain.name
                    if cname not in chain_solvent_finishers:
                        chain_solvent_finishers[cname] = 0
                    if not agent.bankrupt:
                        chain_solvent_finishers[cname] += 1

        for chain_name, chain_obj in COMMODITY_CHAINS.items():
            # Only consider chains that originally had agents (ever seen in map)
            if chain_name not in chain_solvent_finishers:
                continue   # chain was never populated — skip
            if chain_solvent_finishers[chain_name] > 0:
                continue   # still alive

            # Cooldown check
            last_respawn = self._respawn_cooldowns.get(chain_name, -(COOLDOWN + 1))
            if turn - last_respawn < COOLDOWN:
                continue

            # Find spec in player catalogue
            catalogue_key = f"finisher:{chain_name}"
            spec = BUILDING_CATALOGUE.get(catalogue_key)
            if spec is None:
                continue

            # Governor treasury gate
            if self.governor.treasury < SUBSIDY:
                continue

            label   = f"Nueva {spec['label']}"
            profile = make_preset(spec["archetype"], label)
            agent   = _Casa(
                profile       = profile,
                starting_gold = CAPITAL,
                licenses      = {"industry"},
            )
            self.agents.append(agent)

            # Governor subsidy → agent's working capital
            subsidy_paid = min(SUBSIDY, self.governor.treasury)
            self.governor.treasury -= subsidy_paid
            agent.gold += subsidy_paid
            ledger.outside(ledger.EXTERIOR, CAPITAL, "new investor capital")
            # The workshop is a work (obras.py): built in what the house's cash allows.
            _ws = _WS(chain=chain_obj)
            self.obras.open(agent, _ws, "new",
                            _obras.rule_material(agent, "workshop", self.market.get_price), turn)

            self._respawn_cooldowns[chain_name] = turn
            turn_log["events"].append({
                "name": "RESPAWN",
                "description": (
                    f"CADENA ROTA [{chain_name.upper()}]: La Corona funda «{label}» "
                    f"con {CAPITAL + subsidy_paid:.0f} PoE para restaurar la producción "
                    f"(subsidio real: {subsidy_paid:.0f} PoE)."
                ),
            })
