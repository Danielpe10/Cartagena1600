# -*- coding: utf-8 -*-
# runs/main.py  --  Cartagena | Entry Point
#
# Usage (from C:\Games\Cartagena in PowerShell):
#   python runs\main.py                          # auto-saves logs\run_TIMESTAMP.txt
#   python runs\main.py --turns 100 --quiet
#   python runs\main.py --turns 50 --seed 1700
#   python runs\main.py --no-txt                 # skip txt output
#   python runs\main.py --export logs\run.json   # also save JSON

# ── MUST be first: fix sys.path before any project import ─────────────────
import os
import sys

_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
if _ROOT not in sys.path:
    sys.path.insert(0, _ROOT)
# ─────────────────────────────────────────────────────────────────────────

import argparse
import datetime
import threading
from c1600.sim import config
from c1600.sim.engine import SimEngine

def parse_args():
    p = argparse.ArgumentParser(
        prog="cartagena",
        description="Cartagena — Caribbean Clothing Industry Simulation",
    )
    p.add_argument("--turns",  "-t", type=int,  default=config.DEFAULT_TURNS,
                   help=f"Number of simulation turns (default: {config.DEFAULT_TURNS})")
    p.add_argument("--agents", "-a", type=int,  default=config.DEFAULT_COMPANIES,
                   help=f"Number of Weaver agents (default: {config.DEFAULT_COMPANIES})")
    p.add_argument("--seed",   "-s", type=int,  default=config.DEFAULT_SEED,
                   help=f"RNG seed (default: {config.DEFAULT_SEED})")
    p.add_argument("--quiet",  "-q", action="store_true",
                   help="Suppress per-turn terminal output")
    p.add_argument("--export", "-e", type=str,  default=None, metavar="PATH",
                   help="Also write JSON log to PATH")
    p.add_argument("--no-txt", action="store_true",
                   help="Skip automatic .txt log file")
    p.add_argument("--no-html", action="store_true",
                   help="Skip automatic .html report")
    p.add_argument("--html",    type=str, default=None, metavar="PATH",
                   help="Write .html report to a specific PATH instead of auto-named")
    p.add_argument("--txt",    type=str, default=None, metavar="PATH",
                   help="Write .txt log to a specific PATH instead of auto-named")
    p.add_argument("--merchants", type=int, default=0, metavar="N",
                   help="Merchant trade-route agents to add (default 0)")
    p.add_argument("--live", action="store_true",
                     help="Enable live mode")
    p.add_argument("--play", action="store_true",
                   help="Start interactive turn-by-turn game server (opens browser; no auto-run)")
    p.add_argument("--port", type=int, default=5000, metavar="PORT",
                   help="Port for --play / --live server (default: 5000)")
    p.add_argument("--scenario", type=str, default="default", metavar="SCENARIO",
                   help="Scenario preset: 'default' (full game) or 'frontier' (small aldea). "
                        "Frontier overrides --agents, population, housing, and treasury.")
    return p.parse_args()


def main():
    args = parse_args()

    # Auto-create logs\ directory
    logs_dir = os.path.join(_ROOT, "logs")
    os.makedirs(logs_dir, exist_ok=True)

    # ── Interactive game server mode (--play or --live) ───────────────
    # Both flags launch the interactive play_server (turn-by-turn UI).
    # --live is kept as an alias so existing launch scripts keep working.
    if getattr(args, "play", False) or getattr(args, "live", False):
        sys.path.insert(0, _ROOT)
        from c1600.server.play_server import start_server
        start_server(
            scenario     = getattr(args, "scenario", "default"),
            seed         = args.seed,
            port         = getattr(args, "port", 5000),
            open_browser = True,
        )
        return   # start_server() blocks until Ctrl-C

    sim = SimEngine(
        n_agents    = args.agents,
        n_merchants = getattr(args, "merchants", 0),
        seed        = args.seed,
        verbose     = not args.quiet,
        scenario    = getattr(args, "scenario", "default"),
    )

    # (legacy headless server path removed — use --play / --live for the UI)

    sim.run(turns=args.turns)

    # ── TXT output ────────────────────────────────────────────────────
    if not args.no_txt:
        if args.txt:
            txt_path = args.txt
        else:
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            txt_path = os.path.join(
                logs_dir,
                f"run_{ts}_s{args.seed}_t{args.turns}.txt"
            )
        sim.export_txt(txt_path)

    # ── HTML output ───────────────────────────────────────────────────
    if not args.no_html:
        if args.html:
            html_path = args.html
        else:
            ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            html_path = os.path.join(
                logs_dir,
                f"run_{ts}_s{args.seed}_t{args.turns}.html"
            )
        sim.export_html(html_path)

    # ── JSON output (optional) ────────────────────────────────────────
    if args.export:
        parent = os.path.dirname(args.export)
        if parent:
            os.makedirs(parent, exist_ok=True)
        sim.export_json(args.export)


if __name__ == "__main__":
    main()
