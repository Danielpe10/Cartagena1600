# -*- coding: utf-8 -*-
"""
c1600/sim/town_steps.py  --  the town's own turn, part of SimEngine
====================================================================
The town's reserve, labour pool, storage decay and the season's rain (4 to 5c), the slums' toll and the slum sickness
(10a-bis), and whether the city grows (13).

SimEngine takes these from TownSteps, a base class: they were moved out of engine.py on 2026-12-23, their lines as
they were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20).
"""
from __future__ import annotations

from c1600.sim import config
from c1600.systems import agua as _agua
from c1600.systems import encomienda as _encomienda


class TownSteps:
    def _town_regenerates(self, t: int, mods: dict) -> None:
        """Steps 4 to 5c: the town's reserve regenerates, the labour pool, storage decay, the season's rain reaches the cisterns."""
        # ── 4. Town regenerates ────────────────────────────────────────
        # cotton_mult comes from world events only.
        # Housing is managed by the Governor's build fund (governor.act()).
        self.town.regenerate(
            cotton_mult              = mods["cotton_regen_mult"],
            sanitation_effectiveness = self.governor.sanitation_effectiveness,
        )
        if self.goods_allowed is not None:   # era scenario: no reserve of later goods
            for _g in self.town.endowment:
                if _g not in self.goods_allowed:
                    self.town.endowment[_g] = 0.0
        # ── 4b. The encomiendas' tribute in maize and casabe (E80; encomienda.py): founded on the first turn ──
        if not hasattr(self, "encomiendas"):
            self.encomiendas = _encomienda.found(self)
        self.encomienda_paid = _encomienda.tribute(self, t)
        self.town.staples_absent = _encomienda.staples_absent(self)

        # ── 5. Labour pool ─────────────────────────────────────────────
        # Governor sanitation spending boosts base labour pool before events.
        self.town.apply_labour_modifier(
            labour_mult              = mods["labour_mult"],
            sanitation_effectiveness = self.governor.sanitation_effectiveness,
        )

        # ── 5b. Storage decay ──────────────────────────────────────────
        # Applied BEFORE agents plan so they observe already-decayed stock
        # when evaluating planting, hiring, and purchase decisions.
        # Open-air inventories decay at full RESOURCE_DECAY_RATES.
        # Bodega-stored goods decay at BODEGA_DECAY_DISCOUNT × rate.
        if config.STORAGE_DECAY_ENABLED:
            # All agents (Casa or Merchant) decay their own open-air inventory.
            for _agent in self.agents:
                _agent.apply_storage_decay()
            # Bodega Buildings decay tenant goods separately (discounted rate).
            for _bodega in self.bodegas:
                _bodega.apply_decay()
        _agua.turn(self, t)                                      # 5c. the season and the year's rain reach the cisterns (agua.py)

    def _slums_and_sickness(self, turn_log: dict) -> None:
        """Step 10a-bis: the slums' toll on the poor's contentment, the housing crisis, the slum sickness (its countdown, or a new outbreak drawn on the engine's dice), and slum decay set by the Governor's sanitation."""
        # ── 10a-bis. F2.2+F2.3 — Slum effects, disease, sanitation decay ──────
        _slum = self.town.slum_index

        # A. Slum happiness penalty on poor stratum (−5% per threshold exceeded)
        _slum_debuff = 0.0
        for _thresh in (
            config.SLUM_THRESHOLD_LOW,
            config.SLUM_THRESHOLD_MED,
            config.SLUM_THRESHOLD_HIGH,
            config.SLUM_THRESHOLD_CRISIS,
        ):
            if _slum >= _thresh:
                _slum_debuff += config.SLUM_SATISFACTION_PENALTY

        if _slum_debuff > 0:
            self.town.strata_happiness["poor"] = max(
                0.0,
                self.town.strata_happiness.get("poor", 1.0) - _slum_debuff,
            )
            turn_log["events"].append({
                "name": "SLUM",
                "description": (
                    f"Tugurios: índice {_slum:.0%} → "
                    f"contento de los pobres −{_slum_debuff:.0%}."
                ),
            })

        if _slum >= config.SLUM_THRESHOLD_CRISIS:
            turn_log["events"].append({
                "name": "CRISIS",
                "description": (
                    f"¡Crisis de vivienda! Tugurios >{config.SLUM_THRESHOLD_CRISIS:.0%}: "
                    f"Trabajadores exigen acción inmediata del Gobernador."
                ),
            })

        # B. Disease outbreak check / countdown
        _san_spend = self.governor.sanitation_spend
        if _san_spend <= 0:
            _disease_risk = config.DISEASE_RISK_ZERO
        elif _san_spend < 10:
            _disease_risk = config.DISEASE_RISK_LOW
        elif _san_spend <= 25:
            _disease_risk = config.DISEASE_RISK_MED
        else:
            _disease_risk = config.DISEASE_RISK_GOOD

        if self.town.disease_outbreak_turns > 0:
            # Active outbreak: tick down
            self.town.disease_outbreak_turns -= 1
            if self.town.disease_outbreak_turns == 0:
                self.town.disease_penalty = 0.0
                turn_log["events"].append({
                    "name": "DISEASE",
                    "description": (
                        "La epidemia remite. "
                        "La fuerza laboral se recupera gradualmente."
                    ),
                })
        else:
            # No active outbreak: roll for new one when slums are dense
            if _slum > config.SLUM_THRESHOLD_MED and self.rng.random() < _disease_risk:
                _dur = self.rng.randint(
                    config.DISEASE_DURATION_MIN,
                    config.DISEASE_DURATION_MAX,
                )
                self.town.disease_outbreak_turns = _dur
                self.town.disease_penalty = config.DISEASE_WORKER_PENALTY
                turn_log["events"].append({
                    "name": "DISEASE",
                    "description": (
                        f"¡Brote de enfermedad en los tugurios! "
                        f"Hacinamiento {_slum:.0%}, saneamiento {_san_spend:.0f} PoE. "
                        f"Trabajadores −{config.DISEASE_WORKER_PENALTY:.0%} "
                        f"por {_dur} vueltas."
                    ),
                })

        # C. Sanitation-driven slum decay:
        #    Positive rate → housing degrades (capacity drops relative to pop).
        #    Negative rate → active improvement (capacity rises).
        if _san_spend <= 0:
            _decay_rate = config.SLUM_DECAY_ZERO
        elif _san_spend < 10:
            _decay_rate = config.SLUM_DECAY_LOW
        elif _san_spend <= 25:
            _decay_rate = config.SLUM_DECAY_STABLE
        else:
            _decay_rate = config.SLUM_DECAY_GOOD

        _decay_delta = int(_decay_rate * self.town.population)
        # Guard: capacity gain (negative delta) only applies when there is
        # real overcrowding (pop ≥ cap). Good sanitation improves existing
        # slums — it cannot conjure capacity in a town that already has
        # surplus housing. Capacity loss (positive delta) always applies.
        if _decay_delta < 0 and self.town.population < self.town.housing_capacity:
            _decay_delta = 0   # no phantom growth when housing is already surplus
        if _decay_delta != 0:
            # Negative delta (improvement) adds capacity; positive (decay) removes it
            _min_cap = max(1, int(self.town.population * 0.30))
            _max_cap = int(self.town.population * 4.0)
            self.town.housing_capacity = max(
                _min_cap,
                min(
                    _max_cap,
                    self.town.housing_capacity - _decay_delta,
                ),
            )

    # ------------------------------------------------------------------
    # City growth check  (Phase A)
    # ------------------------------------------------------------------

    def _city_growth_check(self) -> str:
        """
        Evaluate growth conditions at end of each turn and adjust population.

        Growth is based on happiness and housing availability.

        If happiness < EMIGRATION_THRESHOLD for 2+ consecutive turns, population
        shrinks via emigration/mortality.

        Returns a log message string, or "" if nothing changed.
        """
        gov  = self.governor
        town = self.town

        # ── Evaluate growth conditions ────────────────────────────────────
        # N3: with the needs buying, growth reads the basic needs met and leaving reads basic food;
        # luxuries feed contentment only (NEEDS_DESIGN §7, answers 3 and 4).
        by_needs = getattr(town, "basic_met", None) is not None
        if by_needs:
            happy = town.basic_met > config.NEEDS_GROWTH_MET
            food = getattr(town, "food_met", None)
            crisis = food is not None and food < config.NEEDS_LEAVE_MET        # 0.0 is hunger, not "unknown" (QA F3)
            measure = "basic needs met={:.2f}".format(town.basic_met)
        else:
            happy = town.happiness > config.GROWTH_HAPPINESS_THRESHOLD
            crisis = town.happiness < config.EMIGRATION_THRESHOLD
            measure = "contentment={:.2f}".format(town.happiness)
        housed   = town.housing_capacity > town.population

        if happy and housed and not (by_needs and crisis):     # a hungry town does not grow (QA F8)
            tier  = town.city_tier
            rate  = config.GROWTH_RATE_BY_TIER.get(tier, 0.008)
            delta = max(1, int(town.population * rate))
            new_pop = min(town.population + delta, config.GROWTH_POP_CAP)

            if new_pop != town.population:
                old_tier = tier
                town.population = new_pop
                new_tier = town.city_tier
                town._emigration_turns = 0

                tier_note = ""
                if new_tier > old_tier:
                    tier_note = f" → tier up to {town.tier_name}!"
                return (
                    f"Population grew +{delta} to {town.population:,}"
                    f" ({measure}){tier_note}"
                )
            town._emigration_turns = 0
            return ""

        # ── Emigration path (happiness crisis) ─────────────────────────
        if crisis:
            town._emigration_turns += 1
            if town._emigration_turns >= 2:
                delta   = max(1, int(town.population * config.EMIGRATION_RATE))
                new_pop = max(config.MIN_POPULATION, town.population - delta)
                town.population        = new_pop
                town._emigration_turns = 0
                return (
                    f"Emigration: -{delta} people ({measure if not by_needs else 'basic food met={:.2f}'.format(town.food_met)},"
                    f" crisis turn 2). Population: {town.population:,}"
                )
            return (
                f"Unhappy population ({measure if not by_needs else 'basic food met={:.2f}'.format(town.food_met)}),"
                f" emigration imminent if sustained."
            )

        # ── No growth and no crisis — list blocking condition ───────────
        town._emigration_turns = 0
        if not happy:
            if by_needs:
                return f"Growth stalled — basic needs met too low ({town.basic_met:.2f} < {config.NEEDS_GROWTH_MET})."
            return (
                f"Growth stalled — happiness too low ({town.happiness:.2f} < "
                f"{config.GROWTH_HAPPINESS_THRESHOLD})."
            )
        if not housed:
            return f"Growth stalled — housing capacity reached ({town.population:,} / {town.housing_capacity:,})."
        return ""
