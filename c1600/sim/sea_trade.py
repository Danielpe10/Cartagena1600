# -*- coding: utf-8 -*-
"""
c1600/sim/sea_trade.py  --  the turn's sea trade, part of SimEngine
====================================================================
What comes in by sea and what sails out, as methods of the engine: imports delivered (9c), the merchants' fleets
embarking, returning and meeting pirates (C, C3), the import orders of the trade houses and the bodegas and the
charters' cargo (D1-D4), and the Governor's own import.

SimEngine takes these from SeaTradeSteps, a base class: they were moved out of engine.py on 2026-12-22, their lines
as they were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20). They read and write the engine
through self as before; run_turn calls _merchants_sail and _import_orders, and _houses_decide calls
_deliver_pending_imports. tools/build_ontology.py counts them as the engine's own methods.
"""
from __future__ import annotations

from typing import List

from c1600.sim import config
from c1600.sim import ledger
from c1600.systems.world import TRADE_ROUTES
from c1600.houses.casa import Casa
from c1600.houses.merchant import Merchant, CargoShipment


class SeaTradeSteps:
    # ------------------------------------------------------------------
    # Governor-triggered import purchase
    # ------------------------------------------------------------------

    def governor_import(self, good: str, quantity: int) -> dict:
        """
        Governor spends treasury to buy `quantity` units of `good` from
        foreign markets at FOB × IMPORT_MARKUP × (1 + current tariff).
        Goods are immediately posted to the local market as sell orders.
        Returns a result dict suitable for JSON serialisation.
        """
        if good not in config.FOB_PRICES:
            return {"ok": False, "error": f"Producto desconocido: {good}"}
        quantity = max(1, int(quantity))
        fob           = config.FOB_PRICES[good]
        tariff        = self.directives.trade_policy.import_tariff(good)
        cost_per_unit = fob * config.IMPORT_MARKUP_FACTOR * (1.0 + tariff)
        total_cost    = cost_per_unit * quantity
        if self.governor.treasury < total_cost:
            return {
                "ok":    False,
                "error": (
                    f"Tesoro insuficiente: se necesitan {total_cost:.1f} PoE, "
                    f"disponibles {self.governor.treasury:.1f} PoE."
                ),
            }
        self.governor.treasury -= total_cost
        ledger.outside(ledger.EXTERIOR, -total_cost, "governor import")
        self.market.post_import_sell_order(-1, good, quantity, cost_per_unit, tariff)
        return {
            "ok":                True,
            "good":              good,
            "quantity":          quantity,
            "cost":              round(total_cost, 2),
            "price_per_unit":    round(cost_per_unit, 2),
            "treasury_remaining": round(self.governor.treasury, 2),
        }

    # ------------------------------------------------------------------
    # F9: Merchant-driven import helpers
    # ------------------------------------------------------------------

    def _deliver_pending_imports(self, turn: int) -> List[str]:
        """
        Deliver matured pending imports to the local market.
        Called BEFORE market.clear() so goods are available in this turn's
        consumer-demand fill.

        Economics per delivery:
          - Sell order posted with agent_id=-1 (foreign source) at
            FOB × IMPORT_MARKUP_FACTOR × (1+tariff).  Market fills it,
            town pays, governor collects almojarifazgo tariff (as usual).
          - Importing Casa is credited FOB × IMPORT_MARKUP_FACTOR × qty
            (their gross revenue net of tariff — they already paid their
            upfront cost when the order was placed).
          - Net profit to Casa = FOB × (IMPORT_MARKUP_FACTOR − IMPORT_COST_FACTOR) × qty.
        """
        msgs: List[str] = []
        still_pending: List[dict] = []
        agent_by_id = {a.id: a for a in self.agents}

        for imp in self._pending_imports:
            if imp["arrive_turn"] > turn:
                still_pending.append(imp)
                continue

            good       = imp["good"]
            qty        = imp["qty"]
            sell_price = imp["sell_price"]   # FOB × MARKUP × (1+tariff)
            tariff     = imp["tariff_rate"]
            importer   = agent_by_id.get(imp["importer_id"])

            # Consigned to the importer: paid when households buy (market.py);
            # unsold units go to the importer's stockroom.
            if importer is not None and not getattr(importer, "bankrupt", False):
                self.market.post_import_sell_order(importer.id, good, qty, sell_price, tariff)
                importer_name = importer.name
            else:
                self.market.post_import_sell_order(-1, good, qty, sell_price, tariff)
                importer_name = "desconocido"

            msgs.append(
                f"Importación llegada: {qty:.0f}×{good} al mercado "
                f"(consignada a {importer_name})."
            )

        self._pending_imports = still_pending
        return msgs

    def _merchant_import_step(self, turn: int) -> List[str]:
        """
        F9: Merchant-driven import ordering.
        Mirrors the export spread logic but inverse — merchants order goods
        from foreign ports when the local price exceeds the import sell price
        by at least MERCHANT_IMPORT_MIN_SPREAD.

        Called AFTER market.clear() so unmet_demand reflects this turn's
        actual shortfalls.

        Spread signal (analogous to Merchant.desired_purchase export spread):
          import_sell_price = FOB × IMPORT_MARKUP_FACTOR × (1+tariff)
          spread = (local_price − import_sell_price) / import_sell_price
          Only order if spread > MERCHANT_IMPORT_MIN_SPREAD

        Self-regulating: goods with local producers have low/negative spread
        (their market price ≈ production cost) → no import triggered.
        Luxury goods with no local producer have high spread → always imports.
        """
        msgs: List[str] = []

        # Trade-licensed Casas (Bodegas/Almacenes) sorted by gold descending
        importers = sorted(
            [
                a for a in self.agents
                if isinstance(a, Casa)
                and "trade" in getattr(a, "licenses", set())
                and not getattr(a, "bankrupt", False)
                and a.gold >= config.MERCHANT_IMPORT_MIN_GOLD
            ],
            key=lambda a: -a.gold,
        )
        if not importers:
            return msgs

        for good, unmet in self.market.unmet_demand.items():
            if unmet < 1.0:
                continue

            # Partial-ordering: allow re-order when in-transit qty is less than
            # 50% of unmet demand (so supply can catch up without waiting full
            # travel time when demand is large relative to the shipment in flight).
            qty_in_transit = sum(
                imp["qty"] for imp in self._pending_imports if imp["good"] == good
            )
            if qty_in_transit >= unmet * 0.5:
                continue  # enough already ordered; wait for delivery
            fob = config.FOB_PRICES.get(good)
            if fob is None:
                continue

            tariff = self.directives.trade_policy.import_tariff(good)

            # Price the town would pay when import arrives at port
            import_sell_price = fob * config.IMPORT_MARKUP_FACTOR * (1.0 + tariff)

            # Current local market price (last traded price this turn)
            local_price = self.market.last_price.get(good, import_sell_price)

            # Spread: how much above import_sell_price is the local price?
            spread = (local_price - import_sell_price) / import_sell_price \
                if import_sell_price > 0 else -1.0
            if spread < config.MERCHANT_IMPORT_MIN_SPREAD:
                continue  # not profitable to import

            # What the merchant pays to the foreign supplier
            cost_per_unit = fob * config.MERCHANT_IMPORT_COST_FACTOR

            # Pick wealthiest importer with enough gold for at least 2 units
            importer = next(
                (a for a in importers if a.gold >= cost_per_unit * 2.0),
                None,
            )
            if importer is None:
                continue

            # Quantity: cover unmet demand, capped by config and gold availability
            max_by_gold = int(importer.gold * 0.40 / cost_per_unit)
            qty = float(int(min(
                unmet,
                config.MERCHANT_IMPORT_MAX_QTY,
                float(max(1, max_by_gold)),
            )))
            if qty < 1.0:
                continue

            # Deduct upfront procurement cost from importer
            upfront = cost_per_unit * qty
            importer.gold -= upfront
            ledger.outside(ledger.EXTERIOR, -upfront, "imports")

            # Queue pending import
            self._pending_imports.append({
                "good":         good,
                "qty":          qty,
                "sell_price":   import_sell_price,
                "tariff_rate":  tariff,
                "arrive_turn":  turn + config.IMPORT_TRAVEL_TURNS,
                "importer_id":  importer.id,
                "upfront_cost": upfront,
            })

            msgs.append(
                f"Importación ordenada: {importer.name} encargó {qty:.0f}×{good} "
                f"(costo {upfront:.1f} PoE, llega vuelta "
                f"{turn + config.IMPORT_TRAVEL_TURNS}, spread {spread:.0%})."
            )

        return msgs

    def _bodega_restock_step(self, turn: int) -> List[str]:
        """
        Threshold-based Bodega restocking (Phase 5: charter queue).

        Instead of waiting for market unmet_demand, Bodega Casas proactively
        maintain buffer stock of imported/luxury goods.  When a good's Casa
        inventory falls below BODEGA_RESTOCK_THRESHOLD_QTY AND less than
        BODEGA_RESTOCK_ORDER_QTY is already in transit/queued, place a charter
        order.  The order waits in bodega_import_queue for an outbound merchant
        whose route passes through the source port; if no merchant picks it up
        within BODEGA_CHARTER_FALLBACK_TURNS, it falls back to _pending_imports.

        Charter price = FOB × IMPORT_COST_FACTOR × MERCHANT_CHARTER_FEE_MULT.
        The 20 % premium (CHARTER_FEE_MULT − 1.0) is paid to the merchant as
        commission when the cargo is assigned via _assign_charter_cargo().
        """
        msgs: List[str] = []

        bod_casas = [
            a for a in self.agents
            if isinstance(a, Casa)
            and a.bodegas_owned
            and not getattr(a, "bankrupt", False)
            and a.gold >= config.MERCHANT_IMPORT_MIN_GOLD
        ]
        if not bod_casas:
            return msgs

        for good in self.stock_goods:
            fob = config.FOB_PRICES.get(good)
            if fob is None:
                continue

            source_ports = config.IMPORT_GOOD_PORTS.get(good, ["portobelo"])

            for bcasa in bod_casas:
                on_hand = bcasa.inventory.get(good, 0.0)
                if on_hand >= config.BODEGA_RESTOCK_THRESHOLD_QTY:
                    continue  # stock healthy, no reorder needed

                # How much is already inbound? (abstract queue + charter queue)
                qty_abstract = sum(
                    imp["qty"] for imp in self._pending_imports
                    if imp["good"] == good and imp["importer_id"] == bcasa.id
                )
                qty_charter = sum(
                    e["qty"] for e in self.bodega_import_queue
                    if e["good"] == good and e["bodega_owner_id"] == bcasa.id
                )
                qty_in_transit = qty_abstract + qty_charter
                order_needed = max(0.0, config.BODEGA_RESTOCK_ORDER_QTY - qty_in_transit)
                if order_needed < 1.0:
                    continue  # enough incoming

                # Charter cost = base cost × CHARTER_FEE_MULT
                cost_per_unit  = fob * config.MERCHANT_IMPORT_COST_FACTOR
                charter_cost   = cost_per_unit * config.MERCHANT_CHARTER_FEE_MULT
                if bcasa.gold < charter_cost * 2.0:
                    continue  # can't afford even minimal charter

                qty = float(int(min(
                    order_needed,
                    bcasa.gold * 0.30 / charter_cost,  # use up to 30% of gold
                )))
                if qty < 1.0:
                    continue

                upfront   = charter_cost * qty
                tariff    = self.directives.trade_policy.import_tariff(good)
                sell_price = fob * config.IMPORT_MARKUP_FACTOR * (1.0 + tariff)

                bcasa.gold -= upfront
                ledger.outside(ledger.EXTERIOR, -upfront, "imports")

                self.bodega_import_queue.append({
                    "good":             good,
                    "qty":              qty,
                    "ports":            list(source_ports),
                    "sell_price":       sell_price,
                    "tariff_rate":      tariff,
                    "upfront_paid":     upfront,
                    "bodega_owner_id":  bcasa.id,
                    "bodega_owner_name": bcasa.name,
                    "queued_turn":      turn,
                    "assigned":         False,
                    "merchant_id":      -1,
                    "merchant_name":    "",
                })

                msgs.append(
                    f"Reabastecimiento (flete): {bcasa.name} encargó {qty:.0f}×{good} "
                    f"de {'/'.join(source_ports)} "
                    f"(stock={on_hand:.1f}, costo {upfront:.1f} PoE)."
                )
                break  # one Bodega Casa handles each good per turn

        return msgs

    def _assign_charter_cargo(self, turn: int) -> List[str]:
        """
        Phase 5: match unassigned bodega_import_queue entries to outbound
        merchant routes.

        For each unassigned entry, scan every active Merchant's cargo for an
        outbound shipment (direction=="export") whose destination is one of the
        entry's acceptable source ports.  When a match is found:
          1. Create a return CargoShipment with direction="return_import".
             turns_left = outbound.turns_left  (remaining outbound leg)
                        + return_route.travel_turns  (inbound leg)
          2. Credit the merchant their commission (CHARTER_FEE_MULT − 1.0 of
             base cost) immediately — a signed advance note historically.
          3. Mark the queue entry as assigned.

        Return CargoShipment arrives at Cartagena.  Engine's Phase C processes
        agent.arrived_returns → posts sell order + credits bodega owner.
        """
        msgs: List[str] = []
        if not self.bodega_import_queue:
            return msgs

        merchants = [
            a for a in self.agents
            if isinstance(a, Merchant) and not getattr(a, "bankrupt", False)
            and getattr(a, "ships_owned", 1) > 0                     # no ship, no charter (E66)
        ]
        if not merchants:
            return msgs

        for entry in self.bodega_import_queue:
            if entry["assigned"]:
                continue

            good         = entry["good"]
            source_ports = entry["ports"]

            # Find first merchant with matching outbound cargo
            matched_merchant  = None
            matched_shipment  = None
            for m in merchants:
                for ship in m.cargo:
                    if ship.direction != "export":
                        continue
                    if ship.destination not in source_ports:
                        continue
                    matched_merchant = m
                    matched_shipment = ship
                    break
                if matched_merchant is not None:
                    break

            if matched_merchant is None:
                continue  # no suitable merchant this turn; will retry or fallback

            # Return route timing
            ret_key   = f"{matched_shipment.destination}→cartagena"
            ret_route = TRADE_ROUTES.get(ret_key)
            ret_turns = ret_route.travel_turns if ret_route else matched_shipment.turns_left
            total_turns = matched_shipment.turns_left + ret_turns

            # Commission = base_cost × (CHARTER_FEE_MULT − 1.0)
            fob        = config.FOB_PRICES.get(good, 1.0)
            base_cost  = fob * config.MERCHANT_IMPORT_COST_FACTOR
            commission = base_cost * (config.MERCHANT_CHARTER_FEE_MULT - 1.0) * entry["qty"]
            matched_merchant.gold              += commission
            ledger.outside(ledger.EXTERIOR, commission, "imports")   # the fee stays with the local carrier
            matched_merchant.revenue_this_turn += commission

            # Build return shipment
            return_ship = CargoShipment(
                resource       = good,
                quantity       = entry["qty"],
                origin         = matched_shipment.destination,
                destination    = "cartagena",
                turns_left     = total_turns,
                buy_price      = base_cost,
                route_key      = ret_key,
                direction      = "return_import",
                consignee_id   = entry["bodega_owner_id"],
                consignee_name = entry["bodega_owner_name"],
            )
            matched_merchant.cargo.append(return_ship)

            # Mark assigned
            entry["assigned"]     = True
            entry["merchant_id"]  = matched_merchant.id
            entry["merchant_name"] = matched_merchant.name

            msgs.append(
                f"Flete asignado: {matched_merchant.name} llevará "
                f"{entry['qty']:.0f}×{good} de {matched_shipment.destination} "
                f"para {entry['bodega_owner_name']} "
                f"(llega ~vuelta {turn + total_turns}, comisión {commission:.1f} PoE)"
            )

        return msgs

    def _pirate_attacks(self, turn_log: dict) -> None:
        """This turn's pirate attacks on the merchants' fleets: an event each, the ships
        lost taken from the merchant (Merchant.lose_ships, E66), the ransom from the treasury."""
        _agents_by_name = {a.name: a for a in self.agents}
        for fleet in self.fleet_manager.fleets:
            for attack in fleet.attack_log:
                turn_log["events"].append({
                    "name":        f"PIRATA_{attack['severity'].upper()}",
                    "description": attack.get("msg", ""),
                })
                m_agent = _agents_by_name.get(attack["merchant"])
                if m_agent and not getattr(m_agent, "bankrupt", False) and attack.get("ships_lost", 0) > 0:
                    m_agent.lose_ships(attack["ships_lost"])
                t_cost = attack.get("treasury_cost", 0.0)
                if t_cost > 0.0:
                    t_cost = min(t_cost, self.governor.treasury)
                    self.governor.treasury -= t_cost
                    ledger.outside(ledger.EXTERIOR, -t_cost, "pirate ransom")

    def _merchants_sail(self, turn_log: dict, solvent_agents: list) -> None:
        """Phases C and C3: merchants embark what they bought, deliver return charters, the fleets are synced and the pirates strike."""
        # ── Phase C: Merchants embark purchased cargo ──────────────────
        # Runs AFTER market.clear() so Stage 2.5 has already bought goods.
        # F3.1: FleetManager is synced BEFORE decide_trade so new shipments
        # get Fleet objects; F3.2 attack_logs are cleared before new pirate rolls.
        self.fleet_manager.clear_attack_logs()
        self.fleet_manager.sync_all(self.agents)

        # Escolta Real strength = floor(escolta_spend / COST_PER_FLEET)
        _escolta_strength = int(
            getattr(self.governor, "escolta_real_spend", 0.0)
            / max(0.01, config.ESCOLTA_REAL_COST_PER_FLEET)
        )

        _agents_by_id_c = {a.id: a for a in self.agents}
        for agent in solvent_agents:
            if not isinstance(agent, Merchant):
                continue
            actions: List[str] = []
            trade_msg = agent.decide_trade(
                self.market, self.world,
                governor=self.governor,
                fleet_manager=self.fleet_manager,
                escolta_strength=_escolta_strength,
            )
            if trade_msg:
                actions.append(trade_msg)

            # C2: deliver arrived return-charter cargo
            # _tick_cargo (inside decide_trade) puts arrived returns in agent.arrived_returns.
            if agent.arrived_returns:
                delivered_keys: List[tuple] = []
                for ret_ship in agent.arrived_returns:
                    if ret_ship.quantity <= 0:
                        continue
                    # Find matching queue entry for sell_price / tariff
                    sell_p  = ret_ship.buy_price * config.IMPORT_MARKUP_FACTOR
                    tariff_ = 0.0
                    for qe in self.bodega_import_queue:
                        if (qe["assigned"]
                                and qe["good"] == ret_ship.resource
                                and qe["bodega_owner_id"] == ret_ship.consignee_id
                                and qe.get("merchant_id") == agent.id):
                            sell_p  = qe["sell_price"]
                            tariff_ = qe["tariff_rate"]
                            delivered_keys.append((qe["good"], qe["bodega_owner_id"]))
                            break

                    # Post to market as import sell order
                    self.market.post_import_sell_order(
                        ret_ship.consignee_id,
                        ret_ship.resource,
                        ret_ship.quantity,
                        sell_p,
                        tariff_,
                    )

                    # The consignee is paid as the cargo sells (market.py).
                    net_rev = ret_ship.quantity * sell_p / max(1.0, 1.0 + tariff_)

                    turn_log["events"].append({
                        "name": "IMPORT",
                        "description": (
                            f"Retorno flete: {agent.name} entregó "
                            f"{ret_ship.quantity:.1f}×{ret_ship.resource} "
                            f"para {ret_ship.consignee_name} "
                            f"(valor {net_rev:.1f} PoE, a la venta)."
                        ),
                    })

                # Remove delivered entries from charter queue
                self.bodega_import_queue = [
                    qe for qe in self.bodega_import_queue
                    if (qe["good"], qe["bodega_owner_id"]) not in delivered_keys
                    or not qe["assigned"]
                    or qe.get("merchant_id") != agent.id
                ]
                agent.arrived_returns.clear()

            # Merge into existing action log (may already have hiring notes)
            existing = turn_log["agent_actions"].get(agent.name, [])
            turn_log["agent_actions"][agent.name] = existing + [a for a in actions if a]

        # ── Phase C3: Fleet sync + pirate attack event processing ──────
        # Re-sync after decide_trade so delivered shipments are pruned and
        # fleet positions reflect the latest turns_remaining values.
        self.fleet_manager.sync_all(self.agents)

        self._pirate_attacks(turn_log)                           # events, ships lost (E66), ransoms

    def _import_orders(self, t: int, turn_log: dict) -> None:
        """Phase D: imports ordered on demand, bodegas restock, charter cargo assigned, stale charters become plain imports."""
        # ── Phase D: Import ordering ────────────────────────────────────
        # D1: Demand-driven imports — trade Casas order when local price
        #     exceeds import cost by > MERCHANT_IMPORT_MIN_SPREAD.
        import_order_msgs = self._merchant_import_step(t)
        for msg in import_order_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})

        # D2: Threshold-based Bodega restocking → charter queue.
        restock_msgs = self._bodega_restock_step(t)
        for msg in restock_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})

        # D3: Assign charter cargo — match queue entries to outbound merchants.
        charter_msgs = self._assign_charter_cargo(t)
        for msg in charter_msgs:
            turn_log["events"].append({"name": "IMPORT", "description": msg})

        # D4: Fallback — stale unassigned entries older than BODEGA_CHARTER_FALLBACK_TURNS
        #     convert to abstract pending imports so goods still arrive eventually.
        fallback_cut   = t - config.BODEGA_CHARTER_FALLBACK_TURNS
        still_queued: List[dict] = []
        for qe in self.bodega_import_queue:
            if not qe["assigned"] and qe["queued_turn"] <= fallback_cut:
                arrive = t + config.IMPORT_TRAVEL_TURNS
                self._pending_imports.append({
                    "good":         qe["good"],
                    "qty":          qe["qty"],
                    "sell_price":   qe["sell_price"],
                    "tariff_rate":  qe["tariff_rate"],
                    "arrive_turn":  arrive,
                    "importer_id":  qe["bodega_owner_id"],
                    "upfront_cost": qe["upfront_paid"],
                })
                turn_log["events"].append({
                    "name": "IMPORT",
                    "description": (
                        f"Flete expirado: {qe['good']} ({qe['qty']:.0f}) de "
                        f"{qe['bodega_owner_name']} → importación abstracta "
                        f"(llega vuelta {arrive})."
                    ),
                })
            else:
                still_queued.append(qe)
        self.bodega_import_queue = still_queued
