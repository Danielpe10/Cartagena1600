# -*- coding: utf-8 -*-
"""
c1600/sim/player_steps.py  --  the player's house in the engine, part of SimEngine
==================================================================================
What the server and the turn ask of the engine for the player: the house added, a building bought or asked for under
licence (E38, E83), a gift to the Governor, the licence's state, a work abandoned, and in the turn the player's
contracts and routes (with the market) and ships and buildings (at the end).

SimEngine takes these from PlayerSteps, a base class: they were moved out of engine.py on 2026-12-22, their lines as
they were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20). They read and write the engine through
self as before.
"""
from __future__ import annotations

from typing import Optional

from c1600.sim import config
from c1600.systems import politics as _politics
from c1600.systems import obras as _obras
from c1600.systems import agua as _agua
from c1600.houses.profile import make_preset
from c1600.houses.casa import Casa
from c1600.buildings.mill import Mill
from c1600.buildings.workshop import Workshop
from c1600.buildings.base import note_out as _note_out
from c1600.buildings.aljibe import make_farm
from c1600.houses.player import PlayerBuilding, PlayerCasa


class PlayerSteps:
    def add_player(
        self,
        name:      str = "El Jugador",
        archetype: str = "comerciante",
    ) -> PlayerCasa:
        """
        Create and register a PlayerCasa for this engine session.
        Must be called before run_turn() for the player to participate.

        Returns the PlayerCasa so the caller can post buy/sell orders.
        """
        self.player = PlayerCasa(name=name, archetype=archetype)
        return self.player

    def add_player_building(
        self,
        chain_name:     str,
        stage:          str,
        operating_budget: float = 0.0,
        custom_name:    Optional[str] = None,
        material:       Optional[str] = None,
        _granted:       bool = False,
    ) -> "PlayerBuilding":
        """
        Have the player acquire a production building.
        `_granted`: a model Governor granted its licence request (player_build_granted): no favour asked (E83).

        The building is a real Agent that joins engine.agents and runs the
        same production/hiring/market logic as every NPC.  Its gold revenue
        is collected each turn and routed to player.gold via building_income().

        Parameters
        ----------
        chain_name       : commodity chain key, e.g. "grain", "textiles", "fish"
        stage            : "primary" | "processor" | "finisher"
                           ("farm" is accepted as an alias for "primary")
        operating_budget : gold seeded into the building (deducted from player)
        custom_name      : override building label (optional)
        material         : thatch | timber | stone (default config.BUILD_NEW_MATERIAL).
                           The building is a work (obras.py): it comes into service
                           when its materials are bought and its turns are done.

        Raises
        ------
        ValueError  if player is None, chain_name/stage/material is unknown, or
                    the player can't pay the work's cost (materials at base
                    prices + labour) + operating_budget, which both go to the
                    building's house.
        """
        from c1600.houses.player import PlayerBuilding, BUILDING_CATALOGUE
        from c1600.houses.profile import make_preset
        from c1600.houses.casa import Casa
        from c1600.buildings.farm import Farm
        from c1600.buildings.mill import Mill
        from c1600.buildings.workshop import Workshop

        if self.player is None:
            raise ValueError("Call add_player() before add_player_building().")

        catalogue_key = f"{stage}:{chain_name}"
        spec = BUILDING_CATALOGUE.get(catalogue_key)
        if spec is None:
            raise ValueError(
                f"Unknown building type '{catalogue_key}'. "
                f"Valid keys: {list(BUILDING_CATALOGUE.keys())}"
            )

        # Look up the commodity chain object
        from c1600.sim.resources import COMMODITY_CHAINS
        chain = COMMODITY_CHAINS.get(chain_name)
        if chain is None:
            raise ValueError(f"Commodity chain '{chain_name}' not found.")

        from c1600.houses.player import STAGE_KIND, new_building_work_cost
        kind = STAGE_KIND.get(stage)
        if kind is None:
            raise ValueError(
                f"Unknown stage '{stage}'. "
                f"Valid player stages: primary (alias: farm), processor, finisher. "
                f"Note: 'integrated' is reserved for NPC-only roster entries."
            )
        material = _agua.material(chain_name, material)          # a cistern in stone (E50)
        if material not in _obras.MATERIALS:
            raise ValueError(f"Unknown material '{material}'. Valid: {list(_obras.MATERIALS)}.")

        # The building is a work (obras.py) that its house pays for: materials on
        # the market and labour each turn. The player pays the house the work's
        # cost (materials at base prices + labour) on top of the operating budget,
        # so the work can be done; both sums go player -> the building's house,
        # inside the city. The work's cost is what the building counts for in the
        # player's worth (PlayerBuilding.cost_paid); the page shows the same figure.
        deed_price = spec["deed_price"]
        work_cost  = new_building_work_cost(stage, material)
        total_cost = work_cost + operating_budget
        # The licence (E38; config.PLAYER_LICENCE_ON): the fee to the Real Caja and the Governor's favour, as a
        # house's FOUND, unless the good is on the archetype's list (player.licence_due).
        fee = self.player.licence_due(catalogue_key, material)
        if fee > 0 and not _granted and self.player_licence_asks(catalogue_key):
            raise ValueError("No licence yet: a model Governor decides it; ask him (player_request_licence).")
        if fee > 0 and not _granted:
            need_f = float(_politics._cfg("GOV_RULE_FAVOUR_LICENCE"))
            has_f = self.politics.favour(self.player.name, self.turn)
            if has_f < need_f:
                raise ValueError(f"No licence: the Governor's favour is {has_f:.0f}, he asks {need_f:.0f} (gifts).")
        if self.player.gold < total_cost + fee:
            raise ValueError(
                f"Insufficient gold. Need {total_cost + fee:.0f} PoE "
                f"(the work {work_cost:.0f}, {kind} in {material}, + licence {fee:.0f} + budget {operating_budget:.0f}), "
                f"have {self.player.gold:.0f}."
            )
        self.player.gold -= total_cost + fee
        self.governor.treasury += fee                 # to the Real Caja: inside the city, as a house's licence

        # Build the agent object (NPC-quality production logic)
        label    = custom_name or spec["label"]
        arch     = spec["archetype"]
        profile  = make_preset(arch, label)
        self._use_counters()

        if stage in ("farm", "primary"):
            land = self.rng.randint(
                config.FARMER_LAND_MIN,
                config.FARMER_LAND_MAX,
            )
            agent = Casa(profile=profile, starting_gold=total_cost, licenses={"farm"})
            _new = make_farm(chain, land, rng=self.rng)

        elif kind == "mill":
            agent = Casa(profile=profile, starting_gold=total_cost, licenses={"industry"})
            _new = Mill(chain=chain)

        else:
            agent = Casa(profile=profile, starting_gold=total_cost, licenses={"industry"})
            _new = Workshop(chain=chain)

        # Bootstrap worker capacity for player buildings.
        # NPC buildings grow _capacity_top slowly from 1; for a player building
        # we seed it immediately from the profile so the player can hire freely.
        # Also mark as player-owned so the productivity multiplier applies.
        _new._capacity_top = profile.max_workers
        _new.is_player_owned = True
        if fee > 0:                                   # the building's own licence (E38), as FOUND records it
            _new.licence = {"turn": int(self.turn), "fee": fee, "house": self.player.name}
            self.politics.grant(self.turn, self.player.name, "negocio: " + label,
                                why="licencia de {:.0f} pesos".format(fee))
        # Not in service until its work is done (obras.py)
        self.obras.open(agent, _new, "new", material, self.turn)

        # Register in engine.agents so it ticks normally every turn
        self.agents.append(agent)

        # Wrap in PlayerBuilding tracker
        pb = PlayerBuilding(
            agent      = agent,
            chain_key  = chain_name,
            stage      = stage,
            label      = label,
            deed_price = deed_price,
            cost_paid  = work_cost,
            working_balance = float(operating_budget),
        )
        self.player.acquire_building(pb)

        return pb

    def player_gift(self, amount: float) -> float:
        """The player gives the Governor a gift (the gates are player_gates.gift): the same move as a house's GIFT, its
        favour counted in the politics book; his purse is spent with the city's notables (the high households).
        Returns the player's favour after it."""
        p = self.player
        if p is None or amount <= 0 or amount > p.gold:
            raise ValueError("no such gift")
        p.gold -= amount
        # this world's ledger, not the process's current one (QA F1); named in the next turn's flows (F2)
        self.ledger.household_between("high", amount, "regalos al gobernador")
        self.politics.gift(self.turn, p.name, _politics.GOVERNOR, amount)
        return self.politics.favour(p.name, self.turn)

    def _model_licences(self) -> bool:
        from c1600.orders import agent_actions as _aa
        return _aa._model_licences(self)

    def player_licence_asks(self, catalogue_key: str) -> bool:
        """This building's licence waits for a model Governor's answer (E83: "Player too"): it is not the archetype's own
        trade and a model holds the office (agent_actions._model_licences)."""
        from c1600.orders import agent_actions as _aa
        from c1600.systems import agua as _agua
        if self.player is None or ":" not in str(catalogue_key) or not _aa._model_licences(self):
            return False
        return self.player.licence_due(catalogue_key, _agua.material(catalogue_key.split(":", 1)[1])) > 0

    def player_request_licence(self, catalogue_key: str, operating_budget: float = 0.0) -> dict:
        """File the player's licence request (E83): what the grant will build, and the fee it will charge then.
        The gates were passed (player_gates.building); nothing is paid now."""
        from c1600.houses.player import BUILDING_CATALOGUE
        from c1600.systems import agua as _agua
        stage, chain_name = catalogue_key.split(":", 1)
        spec = BUILDING_CATALOGUE[catalogue_key]
        material = _agua.material(chain_name)
        fee = self.player.licence_due(catalogue_key, material)
        if self.politics.open_request(self.player.name) is not None:
            raise ValueError("A licence request already waits for the Governor: one at a time.")
        return self.politics.request(self.turn, self.player.name,
                                     {"catalogue_key": catalogue_key, "chain": chain_name, "stage": stage,
                                      "budget": float(operating_budget), "material": material, "place": spec["label"]},
                                     fee, "fundar " + spec["label"])

    def player_build_granted(self, r: dict) -> "PlayerBuilding":
        """The Governor (or the rule) granted the player's request: build it now, the fee and the work paid now."""
        w = r["what"]
        return self.add_player_building(w["chain"], w["stage"], operating_budget=float(w.get("budget", 0.0)),
                                        material=w.get("material"), _granted=True)

    def player_licence(self) -> dict:
        """What the Construir page needs of the licence: the player's favour and what the Governor asks, the
        gifts' limits, and the goods the archetype holds licensed."""
        p, c = self.player, _politics._cfg
        return {"on": bool(config.PLAYER_LICENCE_ON and config.LICENCES_ON),
                "favour": round(self.politics.favour(p.name, self.turn), 1) if p is not None else 0.0,
                "need": float(c("GOV_RULE_FAVOUR_LICENCE")), "half_life": float(c("FAVOUR_HALF_LIFE")),
                "gift_max": round(max(0.0, float(p.gold)) * float(c("GIFT_MAX_SHARE")), 2) if p is not None else 0.0,
                "gifts_left": int(c("GIFTS_PER_TURN")) - (self.politics.gifts_this_turn(p.name, self.turn) if p is not None else 0),
                "licensed_goods": list(getattr(p, "licenses", []) or []),
                "by_request": bool(p is not None and config.PLAYER_LICENCE_ON and config.LICENCES_ON
                                   and self._model_licences()),                              # a model Governor decides (E83)
                "request": dict(self.politics.open_request(p.name) or {}) or None if p is not None else None,
                "answered": [dict(r) for r in self.politics._requests().values()
                             if p is not None and r["house"] == p.name and r["status"] != "open"][-int(config.PLAYER_ANSWERS_SHOWN):]}

    def player_work_abandoned(self, house, events: list) -> float:
        """A player's new building whose work was abandoned (obras.py) is wound up: the
        money and goods left in its house go back to the player (house -> player, both
        inside the city), the building leaves the player's list (and so the player's
        worth), and the empty house leaves the roster. Returns the money handed back."""
        p = self.player
        pb = next((b for b in getattr(p, "buildings", []) if b.agent is house), None) if p is not None else None
        if pb is None:
            return 0.0
        back = max(0.0, float(house.gold))
        house.gold -= back
        p.gold += back
        for g, q in list(house.inventory.items()):
            if q > 0:
                p.inventory[g] = p.inventory.get(g, 0.0) + q
                house.inventory[g] = 0.0
        p.buildings.remove(pb)
        if house in self.agents:
            self.agents.remove(house)
        events.append({"name": "PLAYER_WORK_WOUND_UP", "kind": "player_work_wound_up", "house": house.name,
                       "description": "{} recupera {:.0f} pesos de la obra abandonada de {}.".format(
                           p.name, back, pb.label)})
        return back

    # ------------------------------------------------------------------
    # Player ship ticks  (4.2 Item 5)
    # ------------------------------------------------------------------

    def _tick_player_ships(self, turn: int, turn_log: dict) -> None:
        """
        Advance at-sea player ships by one turn.  When a ship's return_turn
        is reached, sell the cargo at FOB × ship price_mult (port-specific),
        credit the player, and dock the ship.
        """
        if self.player is None:
            return
        from c1600.sim.config import FOB_PRICES as _FOB, EXPORT_PORTS as _PORTS
        default_markup = getattr(config, "SHIP_FOB_SELL_MARKUP", 1.30)

        for ship in getattr(self.player, "ships", []):
            if ship.get("status") != "at_sea":
                continue
            if turn < ship.get("return_turn", turn + 1):
                continue

            # Return resolution — use per-ship price_mult (set at dispatch time)
            good       = ship.get("cargo_good")
            qty        = ship.get("cargo_qty", 0.0)
            dest_key   = ship.get("destination", "portobelo")
            markup     = ship.get("price_mult", default_markup)
            port_label = _PORTS.get(dest_key, {}).get("label", dest_key.capitalize())

            if good and qty > 0:
                fob      = _FOB.get(good, self.market.last_price.get(good, 1.0))
                proceeds = round(qty * fob * markup, 2)
                self.player.gold += proceeds
                ship["last_proceeds"] = proceeds
                turn_log["events"].append({
                    "name": "SHIP_RETURN",
                    "description": (
                        f"Barco «{ship['name']}» regresó de {port_label} "
                        f"con {qty:.1f} u. de {good} "
                        f"vendidas @ {fob*markup:.2f} PoE/u. → +{proceeds:.1f} PoE para el jugador."
                    ),
                })
            else:
                turn_log["events"].append({
                    "name": "SHIP_RETURN",
                    "description": f"Barco «{ship['name']}» regresó de {port_label} vacío.",
                })

            # Dock ship
            ship["status"]      = "docked"
            ship["cargo_good"]  = None
            ship["cargo_qty"]   = 0.0
            ship["destination"] = None

    # ------------------------------------------------------------------
    # Supply contracts
    # ------------------------------------------------------------------

    def _execute_contracts(self, turn: int) -> None:
        """
        Execute player supply contracts before market clears.

        For each active contract the target NPC agent reserves the agreed
        qty from their inventory.  The player pays at most max_price per
        unit; the actual price is the agent's current ask_price (capped at
        max_price).  If the agent holds less than the agreed qty, the
        partial amount is transferred.

        Gold moves immediately; goods move into player.inventory.
        Both sides record the transaction in their turn accounting.
        """
        if self.player is None:
            return
        agents_by_id = {a.id: a for a in self.agents}

        for contract in self.player.contracts:
            if not contract.get("active", True):
                contract["fulfilled_last_turn"] = 0.0
                continue

            agent = agents_by_id.get(contract["agent_id"])
            if agent is None or getattr(agent, "bankrupt", False):
                contract["fulfilled_last_turn"] = 0.0
                continue

            good      = contract["good"]
            wanted    = contract["qty_per_turn"]
            max_price = contract["max_price"]

            # Agent's current ask for this good (fallback to market last price)
            from c1600.sim.resources import BASE_PRICES
            ask = agent.ask_prices.get(good, self.market.last_price.get(good,
                                       BASE_PRICES.get(good, 1.0)))
            price = min(ask, max_price)

            # How much can the agent actually supply?
            available = agent.inventory.get(good, 0.0)
            fulfilled = min(wanted, available)
            if fulfilled < 0.01:
                contract["fulfilled_last_turn"] = 0.0
                continue

            total_cost = fulfilled * price

            # Player must be able to afford it
            if self.player.gold < total_cost:
                # Partial if player has some gold
                affordable = self.player.gold / max(price, 0.001)
                fulfilled  = min(fulfilled, affordable)
                total_cost = fulfilled * price
            if fulfilled < 0.01:
                contract["fulfilled_last_turn"] = 0.0
                continue

            # Execute the transfer
            agent.inventory[good]            = agent.inventory.get(good, 0.0) - fulfilled
            _note_out(agent, good, fulfilled)                     # left its store, not by a sale (sell_cap)
            self.player.inventory[good]      = self.player.inventory.get(good, 0.0) + fulfilled
            self.player.gold                -= total_cost
            agent.gold                      += total_cost
            agent.revenue_this_turn         += total_cost

            # Track alcabala on the agent side (simplified — no extra tax here,
            # the transaction is a direct private contract, not a market trade)
            contract["fulfilled_last_turn"]  = round(fulfilled, 2)
            contract["last_price"]           = round(price, 2)

    # ------------------------------------------------------------------
    # Logistics routes
    # ------------------------------------------------------------------

    def _execute_routes(self, turn: int) -> None:
        """
        Execute player logistics routes before market clears.

        Transfers qty_per_turn units of `good` from source to dest.
        Source/dest: "almacen" (player.inventory) or a building label
        that matches one of player.buildings[i].label.

        If less than qty_per_turn is available, transfers what is there.
        """
        if self.player is None:
            return

        # Build label → building-agent inventory lookup
        label_to_agent = {}
        for pb in self.player.buildings:
            label_to_agent[pb.label] = pb.agent

        def _get_inventory(loc: str):
            """Return inventory dict for 'almacen' or a building label."""
            if loc == "almacen":
                return self.player.inventory
            ag = label_to_agent.get(loc)
            return getattr(ag, "inventory", None) if ag else None

        for route in self.player.routes:
            if not route.get("active", True):
                route["moved_last_turn"] = 0.0
                continue

            good      = route["good"]
            qty       = route["qty_per_turn"]
            src_inv   = _get_inventory(route["source"])
            dst_inv   = _get_inventory(route["dest"])

            if src_inv is None or dst_inv is None:
                route["moved_last_turn"] = 0.0
                continue

            available = src_inv.get(good, 0.0)
            move      = min(qty, available)
            if move < 0.01:
                route["moved_last_turn"] = 0.0
                continue

            src_inv[good]              = src_inv.get(good, 0.0) - move
            dst_inv[good]              = dst_inv.get(good, 0.0) + move
            route["moved_last_turn"]   = round(move, 2)

    def _player_settles(self, t: int, turn_log: dict) -> None:
        """Phase B.2: the player's returning ships, and each building's net into the player's gold."""
        # ── Phase B.2 (ship): Resolve returning player ships ─────────────
        self._tick_player_ships(t, turn_log)

        # ── Phase B.2: Collect building net revenue → player.gold ────────
        # Runs here (after pay_workers step 11 + idle-gold levy step 13a)
        # so that net_this_turn() includes market sales revenue MINUS all
        # operating costs deducted this turn.
        if self.player is not None:
            for _pb in self.player.buildings:
                _income = self.player.building_income(_pb)
                if abs(_income) > 0.01:
                    turn_log["events"].append({
                        "name": "BUILDING_INCOME",
                        "description": (
                            f"{_pb.label} earned {_income:+.2f}g "
                            f"(player gold now {self.player.gold:.2f})"
                        ),
                    })
            # Record P&L AFTER building income so delta includes production net
            self.player.post_market_tick()
