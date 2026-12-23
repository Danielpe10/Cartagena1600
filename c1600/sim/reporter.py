# -*- coding: utf-8 -*-
"""
c1600/sim/reporter.py  --  what the engine prints and the run's text log, part of SimEngine
==========================================================================================
The console's header, each turn's summary when the engine is verbose, the final report of engine.run(), and
export_txt, the run written out as a readable text file.

SimEngine takes these from Reporter, a base class: they were moved out of engine.py on 2026-12-22, their lines as they
were (docs/project/PARTITION_PLAN.md, phase 5; a pure move, ruling C20). They read the engine through self and
change nothing in the world.
"""
from __future__ import annotations

from c1600.sim import config
from c1600.systems import censos as _censos
from c1600.sim.resources import BASE_PRICES, TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN, GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN, INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN, IRON_CHAIN
from c1600.houses.casa import Casa


class Reporter:
    # ------------------------------------------------------------------
    # Final report
    # ------------------------------------------------------------------

    def _print_final_report(self) -> None:
        """Print a compact end-of-simulation summary."""
        from c1600.sim.resources import BASE_PRICES
        w = 70
        print()
        print(chr(9552) * w)
        print("  RESUMEN FINAL — Cartagena de Indias")
        print(chr(9552) * w)

        # City state
        t = self.town
        print(f"  Población : {t.population:,}  |  Contento : {t.happiness:.3f}")
        print(f"  Tesoro    : {self.governor.treasury:.1f} PoE")

        # Agent summary
        alive    = [a for a in self.agents if not a.bankrupt]
        bankrupt = [a for a in self.agents if a.bankrupt]
        print(f"  Agentes   : {len(alive)} activos  /  {len(bankrupt)} quebrados")
        if alive:
            top = sorted(alive, key=lambda a: a.gold, reverse=True)[:5]
            print("  Top 5 por oro:")
            for ag in top:
                print(f"    {ag.name:<28} {ag.gold:>8.1f} PoE")

        # Market prices vs base
        mkt = self.market
        print()
        print("  PRECIOS FINALES (PoE) vs base:")
        spot_goods = [
            "raw_cotton", "cloth", "clothing",
            "grain", "bread",
            "livestock", "cured_meat",
            "rum", "cured_tobacco", "chocolate",
        ]
        for g in spot_goods:
            p    = mkt.get_price(g)
            base = BASE_PRICES.get(g, 0)
            if p and base:
                pct = (p / base - 1) * 100
                print(f"    {g:<22} {p:>7.2f}  ({pct:+.0f}%)")

        print(chr(9552) * w)
        print()

    # ------------------------------------------------------------------
    # Export
    # ------------------------------------------------------------------

    def export_txt(self, path: str) -> None:
        """
        Write a human-readable run log to a .txt file.

        Identical format to the terminal output, but written to disk
        so you can open it in any text editor after the run.
        Useful for debugging without scrolling the terminal.
        """
        import io
        buf = io.StringIO()

        # Header
        w = 70
        buf.write(f"\n{chr(9552)*w}\n")
        buf.write(f"  CARTAGENA — Clothing Industry Simulation\n")
        if self.log:
            n_agents = len(self.log[0].get("agents", []))
            n_turns  = self.log[-1]["turn"]
            buf.write(f"  Agents: {n_agents}  │  Turns: {n_turns}\n")
        buf.write(f"{chr(9552)*w}\n\n")

        # Turn-by-turn
        for tl in self.log:
            sep = chr(9472) * 70
            buf.write(f"\n{sep}\n")
            buf.write(f"  TURN {tl['turn']:>3}  │  Cartagena de Indias, Anno Domini\n")
            buf.write(f"{sep}\n")

            for ev in tl.get("events", []):
                name = ev["name"]
                desc = ev["description"]
                if name == "BANKRUPTCY":
                    buf.write(f"  [!] {desc}\n")
                elif name in ("CROWN", "PENALTY"):
                    buf.write(f"  [Crown] {desc}\n")
                else:
                    buf.write(f"  [Event] {name}  {desc}\n")
            if tl.get("events"):
                buf.write("\n")

            mp = tl.get("market", {})
            _trs = tl.get("trades", [])
            def _vol2(res):
                return sum(t["qty"] for t in _trs if t["resource"] == res)
            buf.write("  MERCADO PRICES (PoE)\n")
            _chains_log = [TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN,
                           GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN,
                           INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN,
                           IRON_CHAIN]
            for _ch in _chains_log:
                _bp_r = BASE_PRICES.get(_ch.raw, 0)
                _bp_i = BASE_PRICES.get(_ch.intermediate, 0)
                _bp_f = BASE_PRICES.get(_ch.finished, 0)
                def _pct(price, base): return f"{(price/base-1)*100:+.0f}%" if base > 0 else ""
                buf.write(
                    f"    {_ch.name:8s}  "
                    f"{_ch.raw}={mp.get(_ch.raw,0):.2f}{_pct(mp.get(_ch.raw,_bp_r),_bp_r)}  "
                    f"{_ch.intermediate}={mp.get(_ch.intermediate,0):.2f}{_pct(mp.get(_ch.intermediate,_bp_i),_bp_i)}  "
                    f"{_ch.finished}={mp.get(_ch.finished,0):.2f}{_pct(mp.get(_ch.finished,_bp_f),_bp_f)}\n"
                )
            buf.write("  MERCADO VOLUMES (units/turn)\n")
            for _ch in _chains_log:
                _vr = _vol2(_ch.raw); _vi = _vol2(_ch.intermediate); _vf = _vol2(_ch.finished)
                if _vr + _vi + _vf > 0:
                    buf.write(
                        f"    {_ch.name:8s}  "
                        f"{_ch.raw}:{_vr:.1f}  "
                        f"{_ch.intermediate}:{_vi:.1f}  "
                        f"{_ch.finished}:{_vf:.1f}\n"
                    )

            gov = tl.get("governor", {})
            buf.write(
                f"  CROWN  | tax={gov.get('tax_rate',0.04):.3f}  "
                f"gini={gov.get('gini') or '-'}  "
                f"equality={gov.get('equality') or '-'}  "
                f"tesoro={gov.get('treasury',0):.0f}PoE\n"
            )
            gspend_parts = []
            if gov.get("guards_spend", 0) > 0:
                gspend_parts.append(f"guardias={gov['guards_spend']:.1f}({gov.get('guards_effectiveness',0):.0%})")
            if gov.get("patrols_spend", 0) > 0:
                gspend_parts.append(f"patrullas={gov['patrols_spend']:.1f}({gov.get('patrols_effectiveness',0):.0%})")
            if gov.get("sanitation_spend", 0) > 0:
                gspend_parts.append(f"sanidad={gov['sanitation_spend']:.1f}({gov.get('sanitation_effectiveness',0):.0%})")
            if gov.get("housing_spend", 0) > 0:
                gspend_parts.append(
                    f"vivienda={gov['housing_spend']:.1f}"
                    f"(fondo={gov.get('housing_build_fund',0):.0f})"
                )
            if gspend_parts:
                buf.write(f"  GASTO  | " + "  ".join(gspend_parts) + "\n")

            tw          = tl.get("town", {})
            labour_pool = tw.get("labour_pool", 2800)
            avail       = tw.get("available_workers", 0)
            employed    = labour_pool - avail
            util_pct    = employed / max(1, labour_pool) * 100
            _end = tw.get('endowment', {})
            buf.write(
                f"  TOWN   | workers avail={avail}  "
                f"employed={employed} ({util_pct:.1f}%)  "
                f"grain={_end.get('grain',0):.0f}  "
                f"livestock={_end.get('livestock',0):.0f}  "
                f"fish={_end.get('fresh_fish',0):.0f}  "
                f"tax={tw.get('tax_collected',0):.1f}PoE\n"
            )

            # Compact workforce line: weavers only
            weaver_snaps = [
                ag for ag in tl.get("agents", [])
                if (not ag.get("bankrupt")
                    and ag.get("agent_type") == "resident"
                    and ag.get("worker_cap", 0) > 0)
            ]
            if weaver_snaps:
                wf_parts = []
                for ag in weaver_snaps:
                    short = ag["name"].split()[0][:8]
                    cap   = ag.get("worker_cap", ag["workers"])
                    k_eff = ag.get("capital", 0.0)
                    k_tag = f"(×{1.0+k_eff/config.CAPITAL_SCALE:.2f})" if k_eff > 0 else ""
                    wf_parts.append(f"{short}:{ag['workers']}/{cap}{k_tag}")
                buf.write(f"  WORKFORCE  | " + "  ".join(wf_parts) + "\n")
            # FARMS compact summary
            farmer_snaps = [
                ag for ag in tl.get("agents", [])
                if ag.get("agent_type") == "farmer" and not ag.get("bankrupt")
            ]
            if farmer_snaps:
                fm_parts = [
                    f"{ag['name'].split()[0][:8]}:{ag.get('land',0)}f"
                    for ag in farmer_snaps
                ]
                buf.write(f"  FARMS      | " + "  ".join(fm_parts) + "\n")
            buf.write("\n")

            buf.write("  CASAS COMERCIALES\n")
            for ag in tl.get("agents", []):
                status  = " [BANKRUPT]" if ag.get("bankrupt") else ""
                inv_str = "  ".join(
                    f"{k}:{v:.0f}" for k, v in ag.get("inventory", {}).items()
                ) or "empty"
                cap     = ag.get("worker_cap", ag["workers"])
                wk_str  = f"{ag['workers']}/{cap}" if cap != ag["workers"] else str(ag["workers"])
                # Compact extras: capital (K), land, merchant cargo
                extras = []
                k_val = ag.get("capital", 0.0)
                if k_val and k_val > 0:
                    k_eff = 1.0 + k_val / config.CAPITAL_SCALE
                    extras.append(f"K={k_val:.0f}PoE(×{k_eff:.2f})")
                land_val = ag.get("land", 0)
                if land_val:
                    extras.append(f"tierra={land_val}f")
                cargo_cnt = ag.get("cargo_count", 0)
                cargo_val = ag.get("cargo_value", 0.0)
                if cargo_cnt:
                    extras.append(f"cargo={cargo_cnt}ship({cargo_val:.0f}PoE)")
                extras_str = "  " + "  ".join(extras) if extras else ""
                buf.write(f"    {ag['name']:<22}{status}\n")
                buf.write(
                    f"      gold={ag['gold']:.1f}PoE  "
                    f"workers={wk_str}  inv: {inv_str}{extras_str}\n"
                )
                for act in tl.get("agent_actions", {}).get(ag["name"], []):
                    buf.write(f"      -> {act}\n")
            buf.write("\n")

            if _trs:
                from collections import defaultdict as _dd2
                by_res2: dict = _dd2(list)
                for _tr in _trs:
                    by_res2[_tr["resource"]].append(_tr)
                _SHOW2 = [
                    "raw_cotton", "indigo", "dye", "thread",
                    "cloth", "luxury_cloth", "foreign_cloth",
                ]
                active2 = [r for r in _SHOW2 if r in by_res2]
                if active2:
                    buf.write("  TRADES (all markets)\n")
                    for res in active2:
                        for tr in by_res2[res]:
                            buf.write(
                                f"    {tr['seller']:<22} -> {tr['buyer']:<8} "
                                f"{tr['qty']:.1f}x{tr['resource']} "
                                f"@ {tr['price']:.2f}PoE\n"
                            )

        # Final report
        buf.write(f"\n{chr(9552)*w}\n")
        buf.write(f"  FINAL REPORT — after {self.turn} turns\n")
        buf.write(f"{chr(9552)*w}\n")

        all_agents = [a.snapshot() for a in self.agents]
        survivors  = sum(1 for a in all_agents if not a["bankrupt"])
        bankrupt   = sum(1 for a in all_agents if a["bankrupt"])
        buf.write(f"  Survivors: {survivors}  |  Bankruptcies: {bankrupt}\n\n")

        ranked = sorted(self.agents, key=lambda a: a.gold, reverse=True)
        buf.write("  RANKING (by gold)\n")
        for i, a in enumerate(ranked, 1):
            status  = "BANKRUPT" if a.bankrupt else ("no building" if isinstance(a, Casa) and not a.buildings else "active")
            peak    = max(a.gold_history)    if a.gold_history    else 0
            avg_rev = (
                sum(a.revenue_history) / len(a.revenue_history)
                if a.revenue_history else 0
            )
            cap    = getattr(a, "_capacity_top", a.workers)
            wk_str = f"{a.workers}/{cap}"
            buf.write(
                f"    {i}. {a.name:<22} {a.gold:>8.1f} PoE  [{status}]  "
                f"workers={wk_str}  peak={peak:.0f}  avg_rev/turn={avg_rev:.1f}\n"
            )

        # Labour Market summary
        buf.write("\n  LABOUR MARKET\n")
        labour_pool = getattr(self.town, "labour_pool", self.town.population)
        employed    = labour_pool - self.town.available_workers()
        util_pct    = employed / max(1, labour_pool) * 100
        buf.write(f"    Pool: {labour_pool}  |  Employed: {employed} / {labour_pool} ({util_pct:.1f}%)\n\n")
        for a in self.agents:
            max_cap = getattr(a, "_capacity_top", None)
            if a.bankrupt:
                tag = "[BANKRUPT]"
            elif max_cap is None:
                tag = ""
            else:
                tag = "AT MAX" if max_cap >= config.MAX_ABSOLUTE_WORKERS else ""
            cap_str = str(max_cap) if max_cap is not None else "—"
            capital = getattr(a, "capital", None)
            k_str   = f"  capital={capital:.0f}PoE(×{1.0+capital/config.CAPITAL_SCALE:.2f})" if capital else ""
            land    = getattr(a, "land", None)
            l_str   = f"  land={land}f" if land is not None and land > 0 else ""
            buf.write(f"    {a.name:<22}  workers={a.workers}  cap={cap_str}  {tag}{k_str}{l_str}\n")

        buf.write("\n  MARKET PRICES (final)\n")
        for r, p in self.market.price_snapshot().items():
            base  = BASE_PRICES[r]
            delta = ((p - base) / base) * 100
            buf.write(f"    {r:<15} {p:.2f} PoE  (base {base:.2f}, {delta:+.1f}%)\n")

        gov = self.governor.snapshot()
        buf.write(
            f"\n  GOVERNOR  | tax={gov['tax_rate']}  "
            f"treasury={gov.get('treasury',0):.0f}PoE  "
            f"gini={gov['gini']}  "
            f"equality={gov['equality']}\n"
        )
        buf.write(f"  Crown tax revenue total: {self.town.tax_collected:.1f} PoE\n")
        buf.write(
            f"  Tesorería final: {gov['treasury']:.1f} PoE  "
            f"(guardias {gov.get('guards_effectiveness', 0):.0%}  "
            f"patrullas {gov.get('patrols_effectiveness', 0):.0%}  "
            f"sanidad {gov.get('sanitation_effectiveness', 0):.0%})\n"
        )
        convent = _censos.report_lines(self.log)             # the convent's book (censos.py); nothing with censos off
        if convent:
            buf.write("\n" + "\n".join(convent) + "\n")
        buf.write(f"{chr(9552) * w}\n")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(buf.getvalue())
        print(f"  Log exported -> {path}")

    # ------------------------------------------------------------------
    # Helpers: terminal pretty-print  (used by run())
    # ------------------------------------------------------------------

    def _print_header(self, turns: int) -> None:
        w = 70
        print(f"\n{'═' * w}")
        print("  CARTAGENA — Clothing Industry Simulation")
        print(f"  Agents: {len(self.agents)}  │  Turns: {turns}")
        print("═" * w)
        for a in self.agents:
            print(
                f"  {a.name:<22} ({a.profile.archetype:<22})  "
                f"α={a.profile.alpha:.2f}  β={a.profile.beta:.2f}  "
                f"gold={a.gold:.0f}PoE"
            )
        print(f"{'═' * w}\n")

    def _print_turn(self, snapshot: dict) -> None:
        w = 70
        print(f"{'─' * w}")
        t = snapshot.get("turn", "?")
        print(f"  TURN {t:>3}  │  Cartagena de Indias, Anno Domini")

        for ev in snapshot.get("events", []):
            tag = (
                "  ⚠  " if ev["name"] == "BANKRUPTCY"
                else "  ♔  " if ev["name"].startswith("CROWN")
                else "  ★  "
            )
            print(f"{tag}{ev['name']:<22}  {ev['description']}")

        mkt      = snapshot.get("market", {})
        all_trades = mkt.get("trades", [])

        def _vol(res):
            return sum(t["qty"] for t in all_trades if t["resource"] == res)

        def _pct2(price, base):
            if base > 0:
                return f"{(price / base - 1) * 100:+.0f}%"
            return ""

        from c1600.sim.resources import TEXTILES_CHAIN, SPIRITS_CHAIN, TOBACCO_CHAIN, CACAO_CHAIN, GRAIN_CHAIN, MEAT_CHAIN, FISH_CHAIN, INDIGO_CHAIN, QUINA_CHAIN, GOLD_CHAIN, IRON_CHAIN
        chains = [
            TEXTILES_CHAIN, SPIRITS_CHAIN,
            TOBACCO_CHAIN,  CACAO_CHAIN,
            GRAIN_CHAIN,    MEAT_CHAIN,
            FISH_CHAIN,     INDIGO_CHAIN,
            QUINA_CHAIN,    GOLD_CHAIN,
            IRON_CHAIN,
        ]
        goods = []
        for ch in chains:
            for attr in ("raw", "intermediate", "finished"):
                g = getattr(ch, attr, None)
                if g and g not in goods:
                    goods.append(g)

        print("  MERCADO PRICES (PoE)")
        price_lines = []
        for g in goods:
            p    = mkt.get(g, BASE_PRICES.get(g, 0))
            base = BASE_PRICES.get(g, 0)
            pct  = _pct2(p, base)
            price_lines.append(f"    {g:8s}={p:.2f}  {pct}")
        print("  ".join(price_lines))

        print("  MERCADO VOLUMES (units/turn)")
        vol_lines = []
        for g in goods:
            v = _vol(g)
            if v > 0:
                vol_lines.append(f"    {g:8s}:{v:.1f}")
        if vol_lines:
            print("  ".join(vol_lines))

        gov = snapshot.get("governor", {})
        print(
            f"  CROWN  │ tax={gov.get('tax_rate', '?')}  "
            f"gini={gov.get('gini', '—')}  "
            f"equality={gov.get('equality', '—')}  "
            f"tesoro={gov.get('treasury', 0):.0f}PoE  "
            f"guardias={gov.get('guards_spend', 0):.0f}("
            f"{gov.get('guards_effectiveness', 0):.0%})  "
            f"patrullas={gov.get('patrols_spend', 0):.0f}("
            f"{gov.get('patrols_effectiveness', 0):.0%})  "
            f"sanidad={gov.get('sanitation_spend', 0):.0f}("
            f"{gov.get('sanitation_effectiveness', 0):.0%})  "
            f"vivienda={gov.get('housing_spend', 0):.0f}"
            f"(fondo={gov.get('housing_build_fund', 0):.0f})"
            f"(fondo={gov.get('housing_build_fund', 0):.0f})"
        )

        town = snapshot.get("town", {})
        labour_pool = town.get("labour_pool", 0)
        avail       = town.get("available_workers", 0)
        employed    = labour_pool - avail
        util_pct    = employed / max(1, labour_pool) * 100
        grain    = town.get("endowment", {}).get("grain", 0)
        livestock = town.get("endowment", {}).get("livestock", 0)
        fish     = town.get("endowment", {}).get("fresh_fish", 0)
        print(
            f"  CIUDAD │ pop={town.get('population', '?')}  "
            f"housing={town.get('housing_capacity', '?')}/{town.get('population', '?')} "
            f"({town.get('happiness_overall', town.get('happiness', 0)) * 100:.0f}%)  "
            f"cont={town.get('happiness', 0):.3f}"
        )

        agents = snapshot.get("agents", [])
        solvent  = [a for a in agents if not a.get("bankrupt")]
        bankrupt = [a for a in agents if     a.get("bankrupt")]
        print(
            f"  AGENTS │ {len(solvent)} activos  {len(bankrupt)} quebrados"
        )
        for ag in agents[:6]:
            status = (
                "BANKRUPT" if ag.get("bankrupt")
                else f"gold={ag.get('gold', 0):.0f}"
            )
            print(f"    {ag['name']:<28}  {status}")
        if len(agents) > 6:
            print(f"    … ({len(agents) - 6} más agentes no mostrados)")
        print()
