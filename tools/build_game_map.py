# -*- coding: utf-8 -*-
"""tools/build_game_map.py -- the whole game on one page: its systems, how far each is built, how they connect.

Writes scriptoutputs/game_map.html (git-ignored) FROM THE CODE, the ontology, the config switches and git:

    python tools/build_game_map.py              # write the page
    python tools/build_game_map.py --json       # print the figures instead
    python tools/build_game_map.py --out PATH   # write the page somewhere else

A row is a game system, not a file. SYSTEMS below is the one hand-kept table: which modules, design
documents, switches and order verbs belong to a system, and the words that name it in the brain's and the
view's code. Everything else is measured. A module or a verb that no row claims is listed on the page under
"Not on the map", so the table cannot fall behind unseen.

What the columns mean, and how far to trust them:
    design   a design document exists for the system (the file is there; its status line is not read)
    sim      lines of simulation code in the system's modules
    on       its config switches, read from c1600/sim/config.py ("always" = no switch)
    verbs    order verbs a house can give that belong to it (studio/ontology.json, order_verbs)
    brain    lines of c1600/brain that name it: a hint that the agents are told about it, not a proof
    view     lines of the server pages and static/ that name it: a hint that a person can see it
    tests    test files that import one of its modules (a module tested only through whole runs reads low)
    changes  commits in the last 30 days that touched one of its modules
"""
import ast
import datetime
import json
import os
import re
import subprocess
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "scriptoutputs", "game_map.html")
DAYS = 30

# id, name, area, modules, docs, switches, verbs, words (a regular expression, matched without case)
SYSTEMS = [
    # ---- core: the economy
    dict(id="market", name="Market and prices", area="core", group="Economy",
         modules=["c1600/systems/market.py"], docs=["docs/archive/ECONOMY_REVIEW_2026-12-09.md"],
         switches=["DEMAND_AT_OFFER_PRICE", "CLASS_PURSES"], verbs=["PRICE", "DUMP", "STOCK"],
         words=r"\bmarket\b|\bprice"),
    dict(id="production", name="Production and buildings", area="core", group="Economy",
         modules=["c1600/buildings/base.py", "c1600/buildings/farm.py", "c1600/buildings/mill.py",
                  "c1600/buildings/workshop.py", "c1600/buildings/__init__.py"],
         docs=[], switches=["LICENCES_ON", "RULE_FOUND_ON", "SKILLS_ENABLED", "STAFF_MAKE_WHAT_SELLS"],
         verbs=["HIRE", "FIRE", "FOUND"], words=r"\bfarm|\bmill\b|workshop|\bhire|licen[cs]e"),
    dict(id="town", name="Town, households and needs", area="core", group="Economy",
         modules=["c1600/systems/town.py", "c1600/systems/needs.py", "c1600/sim/town_steps.py",
                  "c1600/sim/income_steps.py", "c1600/buildings/housing.py"],
         docs=["docs/core/NEEDS_DESIGN.md"], switches=[], verbs=[],
         words=r"\bneeds?\b|household|\bstrat|happiness|\bslum"),
    dict(id="staples", name="Staples: wheat, maize, casabe", area="core", group="Economy",
         modules=["c1600/systems/trigo.py"], docs=["docs/core/STAPLES_DESIGN.md"],
         switches=["SEA_WHEAT_ON"], verbs=[], words=r"wheat|maize|casabe|\btrigo"),
    dict(id="credit", name="Credit and censos", area="core", group="Economy",
         modules=["c1600/systems/censos.py", "c1600/sim/credit_steps.py"],
         docs=["docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md"], switches=["CENSOS_ON", "CREDIT_ENABLED"],
         verbs=["CENSO", "REDIMIR", "REPAY"], words=r"\bcenso|\bloan|\bcredit"),
    dict(id="sea", name="Sea trade and the fleets", area="core", group="Economy",
         modules=["c1600/systems/fleet.py", "c1600/sim/sea_trade.py", "c1600/houses/merchant.py",
                  "c1600/houses/dye_importer.py", "c1600/systems/retornos.py", "c1600/systems/world.py",
                  "c1600/systems/trade_policy.py"],
         docs=["docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md"], switches=["RETORNO_ON"], verbs=[],
         words=r"\bfleet|\bflota|\bship|galle|\bimport|\bexport"),
    dict(id="water", name="Water and cisterns", area="core", group="Economy",
         modules=["c1600/systems/agua.py", "c1600/buildings/aljibe.py"],
         docs=["docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md"],
         switches=["WATER_ON", "ALJIBE_GROWS", "AGUADA_ON"], verbs=[], words=r"\bwater|aljibe|\bagua|cistern"),
    dict(id="abasto", name="Abasto and the Fiel Ejecutor", area="core", group="Economy",
         modules=["c1600/systems/abasto.py", "c1600/systems/fiel.py"],
         docs=["docs/core/PLAN_FLEET_WATER_ABASTO_CENSOS.md"],
         switches=["ABASTO_ON", "ABASTO_WATER_ON", "FIEL_ON", "FIEL_RESERVE_AT_TASA"],
         verbs=["OVERCHARGE", "INSPECT", "BRIBE"], words=r"abasto|\bfiel\b|obligado"),
    dict(id="storage", name="Storage and shops", area="core", group="Economy",
         modules=["c1600/buildings/bodega.py", "c1600/sim/bodega_steps.py", "c1600/systems/tiendas.py"],
         docs=[], switches=["STORAGE_DECAY_ENABLED", "TIENDAS_ON", "BODEGA_KEEPS_SEIZED"], verbs=[],
         words=r"bodega|tienda|storage"),
    dict(id="works", name="Works, wear and the wall", area="core", group="Economy",
         modules=["c1600/systems/obras.py", "c1600/systems/muralla.py"],
         docs=["docs/core/REBUILDING_SYSTEM.md", "docs/core/CONSTRUCTION_ECONOMY_REVIEW.md"],
         switches=["WEAR_ENABLED", "MURALLA_ENABLED"], verbs=["REBUILD", "REPAIR", "BID"],
         words=r"muralla|\bobras?\b|rebuild|repair|\bwall\b"),
    dict(id="encomienda", name="Encomienda", area="core", group="Economy",
         modules=["c1600/systems/encomienda.py"], docs=[], switches=["ENCOMIENDA_ON"], verbs=[],
         words=r"encomienda|encomendero"),
    # ---- core: power and people
    dict(id="governor", name="Governor and the treasury", area="core", group="Power and people",
         modules=["c1600/systems/governor.py"], docs=["docs/core/POLITICS_DESIGN.md"],
         switches=["SITUADO_VIA_TREASURY", "CROWN_REVOKE_ON", "LICENCE_REQUESTS_ON"],
         verbs=["TAX", "TARIFF", "SPEND", "DENY", "GRANT", "REVOKE", "SEIZE", "FINE", "PARDON", "DISMISS",
                "INQUIRE", "VETO"],
         words=r"governor|gobernador|treasury|situado"),
    dict(id="cabildo", name="Cabildo", area="core", group="Power and people",
         modules=["c1600/systems/cabildo.py"], docs=["docs/core/POLITICS_DESIGN.md"], switches=[],
         verbs=["STAND", "WITHDRAW", "VOTE", "TASA", "BREAK", "NOMINATE", "RESOLVE", "AYE", "NAY"],
         words=r"cabildo|regidor|\btasa\b"),
    dict(id="politics", name="Favour, debt, contraband, residencia", area="core", group="Power and people",
         modules=["c1600/systems/politics.py", "c1600/systems/residencia.py"],
         docs=["docs/core/POLITICS_DESIGN.md"], switches=[],
         verbs=["GIFT", "DEMAND", "FORGIVE", "SMUGGLE", "DENOUNCE"],
         words=r"favou?r|contraband|smuggl|residencia|\bdebt"),
    dict(id="guilds", name="Guilds and petitions", area="core", group="Power and people",
         modules=["c1600/systems/gremios.py", "c1600/systems/petitions.py"],
         docs=["docs/agents/AGENT_SYSTEM_DESIGN.md"], switches=[],
         verbs=["GREMIO", "JOIN", "LEAVE", "PETITION"], words=r"gremio|guild|petition"),
    dict(id="letters", name="Letters, deals and house cards", area="core", group="Power and people",
         modules=["c1600/systems/messages.py", "c1600/systems/relations.py", "c1600/systems/cards.py"],
         docs=["docs/agents/AGENT_SYSTEM_DESIGN.md"], switches=[],
         verbs=["OFFER", "ACCEPT", "REJECT", "SAY", "SEEK"], words=r"\bletter|\boffer|\bdeal\b|relations?\b"),
    dict(id="intel", name="Intel and lies", area="core", group="Power and people",
         modules=["c1600/systems/intel.py"], docs=["docs/core/INTEL_AND_LIES.md"], switches=[],
         verbs=["SPY"], words=r"\bintel|\bspy|\bspies|\blie[sd]?\b"),
    dict(id="people", name="People, families and calidad", area="core", group="Power and people",
         modules=["c1600/systems/people.py", "c1600/systems/character.py", "c1600/systems/laurels.py"],
         docs=["docs/core/SOCIETY_FAITH_INQUISITION.md"], switches=[], verbs=["PROBANZA"],
         words=r"calidad|limpieza|probanza|\bfamil|laurel|\btrait"),
    dict(id="faith", name="Faith and the Holy Office", area="core", group="Power and people",
         modules=[], docs=["docs/core/SOCIETY_FAITH_INQUISITION.md"], switches=[], verbs=[],
         words=r"inquisi|holy office|santo oficio|tribunal",
         note="Workplans S2 and later; no module of its own"),
    dict(id="health", name="Health and sickness", area="core", group="Power and people",
         modules=[], docs=[], switches=[], verbs=[],
         words=r"sickness|epidem|\bfever|disease|sanitation",
         note="Four older mechanics live inside town, events, governor and people; the design page is on "
              "branch health-design"),
    # ---- core: the frame
    dict(id="events", name="Events and the chronicle", area="core", group="The frame",
         modules=["c1600/sim/events.py", "c1600/sim/chronicle.py"], docs=[], switches=[], verbs=[],
         words=r"\bevents?\b|chronicle|cr[oó]nica"),
    dict(id="prologue", name="Prologue of 1585 and the ransom", area="core", group="The frame",
         modules=["c1600/systems/prologo.py", "c1600/systems/rescate.py", "c1600/sim/prologue.py"],
         docs=["docs/world/PROLOGUE_1585.md"], switches=["START_1586_THIRDS", "START_1586_SAME_FOR_ALL"],
         verbs=[], words=r"prolog|rescate|ransom|drake"),
    dict(id="houses", name="Rule-driven houses", area="core", group="The frame",
         modules=["c1600/houses/base.py", "c1600/houses/casa.py", "c1600/houses/profile.py",
                  "c1600/houses/__init__.py"],
         docs=["docs/archive/STUDY_HOUSE_FAILURES_2026-12-18.md"],
         switches=["OWNER_DRAW_CARRIES_LOSSES", "IDLE_HANDS_GO_AT_ONCE"], verbs=["HOLD"],
         words=r"archetype|\bcasa\b|hacendado"),
    dict(id="orders", name="Orders: parse, gate, apply", area="core", group="The frame",
         modules=["c1600/orders/agent_actions.py", "c1600/orders/__init__.py"],
         docs=["docs/agents/AGENT_ARCHITECTURE_REVIEW.md"], switches=[], verbs=[],
         words=r"\bverbs?\b|\borders?\b"),
    dict(id="engine", name="Engine, saves and the report", area="core", group="The frame",
         modules=["c1600/sim/engine.py", "c1600/sim/worldstate.py", "c1600/sim/reporter.py",
                  "c1600/sim/__init__.py"],
         docs=["docs/project/ARCHITECTURE.md", "docs/project/FOUNDATION_PLAN.md"], switches=[], verbs=[],
         words=r"turn_log|run_turn|worldstate"),
    dict(id="numbers", name="Numbers, goods and the ledger", area="core", group="The frame",
         modules=["c1600/sim/config.py", "c1600/sim/resources.py", "c1600/sim/ledger.py",
                  "c1600/sim/glossary.py", "c1600/__init__.py"],
         docs=["docs/core/UNITS_AND_TIME.md", "docs/core/ECONOMY_JOURNAL.md"], switches=[], verbs=[],
         words=r"\bconfig\.|ledger"),
    # ---- the player
    dict(id="player", name="The player's house and seat", area="view", group="The player",
         modules=["c1600/houses/player.py", "c1600/sim/player_steps.py", "c1600/orders/player_gates.py",
                  "c1600/server/seat_cards.py", "c1600/server/seat_desk.py", "c1600/server/seat_play.py",
                  "c1600/server/seat_sheets.py", "c1600/server/seat_town.py"],
         docs=["docs/world/GAME_CONCEPT.md", "docs/view/SEAT_UI_PLAN.md", "docs/view/SEAT_STORY_PLAN.md"],
         switches=["PLAYER_LICENCE_ON"], verbs=[], words=r"\bseat\b|\bplayer"),
    # ---- agents
    dict(id="brain", name="Brain: briefing and model calls", area="agents", group="Agents",
         modules=["c1600/brain/cerebro_cartagena.py", "c1600/brain/run_log.py", "c1600/brain/__init__.py"],
         docs=["docs/agents/AGENT_SYSTEM_DESIGN.md", "docs/agents/TOKEN_ECONOMY.md",
               "docs/agents/LOCAL_MODELS.md"],
         switches=[], verbs=[], words=r"briefing|\bbrain\b"),
    dict(id="loop", name="Agent loop: looks and tools", area="agents", group="Agents",
         modules=["c1600/brain/loop_brain.py", "c1600/brain/loop_providers.py", "c1600/brain/loop_tools.py",
                  "c1600/brain/books.py"],
         docs=["docs/agents/AGENT_LOOP_DESIGN.md", "docs/agents/AGENT_LOOP_AUDIT.md"],
         switches=[], verbs=[], words=r"loop_"),
    dict(id="memory", name="Agent memory and undertakings", area="agents", group="Agents",
         modules=["c1600/brain/house_memory.py", "c1600/brain/undertakings.py", "c1600/brain/behaviour.py"],
         docs=["docs/agents/AGENT_MEMORY_DESIGN.md"], switches=[], verbs=[], words=r"memory|undertaking"),
    # ---- view
    dict(id="server", name="Game server and run record", area="view", group="View",
         modules=["c1600/server/play_server.py", "c1600/server/run_record.py", "c1600/server/replay.py",
                  "c1600/server/__init__.py"],
         docs=["docs/project/DOCKER.md"], switches=[], verbs=[], words=r"run_record|replay"),
    dict(id="spectate", name="Spectator view", area="view", group="View",
         modules=["c1600/server/spectate.py"], docs=["docs/view/VISTA_PLAN.md", "docs/view/FX_PLAN.md"],
         switches=[], verbs=[], words=r"spectate|vista"),
    dict(id="maps", name="Maps and the 1586 layer", area="view", group="View",
         modules=["c1600/map/ashes_layer.py", "c1600/map/ashes_view.py", "c1600/map/city_map.py",
                  "c1600/map/maps.py", "c1600/map/plan_lots.py", "c1600/map/real_map.py",
                  "c1600/map/__init__.py"],
         docs=["docs/view/MAP_1586.md", "docs/view/ART_ACT1_ASHES.md"], switches=[], verbs=[],
         words=r"real_map|city_map|ashes|\blots?\b"),
]

BRAIN_GLOBS = ["c1600/brain"]
VIEW_FILES = ["c1600/server/spectate.py", "c1600/server/seat_cards.py", "c1600/server/seat_desk.py",
              "c1600/server/seat_play.py", "c1600/server/seat_sheets.py", "c1600/server/seat_town.py",
              "static/main.js", "static/game.js", "static/seat.js", "static/spectate.html", "static/game.html",
              "static/vista3d.html", "static/vista3d/main.js"]


def _read(rel):
    try:
        with open(os.path.join(ROOT, rel), encoding="utf-8", errors="ignore") as f:
            return f.read()
    except OSError:
        return ""


def _py_files(rel_dir):
    out = []
    for d, _dirs, files in os.walk(os.path.join(ROOT, rel_dir)):
        if "__pycache__" in d:
            continue
        for f in sorted(files):
            if f.endswith(".py"):
                out.append(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/"))
    return sorted(out)


def _imports(rel):
    """The c1600 modules a file imports, as file paths."""
    try:
        tree = ast.parse(_read(rel))
    except SyntaxError:
        return set()
    names = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("c1600"):
            names.add(n.module)
            for a in n.names:
                names.add(n.module + "." + a.name)
        elif isinstance(n, ast.Import):
            for a in n.names:
                if a.name.startswith("c1600"):
                    names.add(a.name)
    out = set()
    for name in names:
        p = name.replace(".", "/") + ".py"
        if os.path.exists(os.path.join(ROOT, p)):
            out.add(p)
    return out


def _commits_by_file(days):
    try:
        raw = subprocess.run(["git", "log", "--since=%d.days" % days, "--name-only", "--pretty=format:@%h"],
                             cwd=ROOT, capture_output=True, text=True, encoding="utf-8", errors="ignore").stdout
    except OSError:
        return {}
    by_file, commit = {}, None
    for line in raw.splitlines():
        if line.startswith("@"):
            commit = line[1:]
        elif line.strip():
            by_file.setdefault(line.strip(), set()).add(commit)
    return by_file


def _git(*args):
    try:
        return subprocess.run(["git"] + list(args), cwd=ROOT, capture_output=True, text=True).stdout.strip()
    except OSError:
        return ""


def _hits(pattern, texts):
    rx = re.compile(pattern, re.I)
    return sum(1 for t in texts for line in t.splitlines() if rx.search(line))


def measure():
    from c1600.sim import config
    onto = json.loads(_read("studio/ontology.json") or "{}")
    all_verbs = list(onto.get("order_verbs", {}).get("items", {}))
    all_modules = _py_files("c1600")
    owner = {}
    for s in SYSTEMS:
        for m in s["modules"]:
            owner[m] = s["id"]
    commits = _commits_by_file(DAYS)
    brain_texts = [_read(p) for d in BRAIN_GLOBS for p in _py_files(d)]
    view_texts = [_read(p) for p in VIEW_FILES]
    test_imports = {t: _imports(t) for t in _py_files("tests")}

    rows, edges = [], {}
    for s in SYSTEMS:
        mods = [m for m in s["modules"] if os.path.exists(os.path.join(ROOT, m))]
        missing = [m for m in s["modules"] if m not in mods]
        loc = sum(_read(m).count("\n") for m in mods)
        touched = set()
        for m in mods:
            touched |= commits.get(m, set())
        tests = sorted(t for t, imp in test_imports.items() if imp & set(mods))
        switches = {k: getattr(config, k, None) for k in s["switches"]}
        docs = [d for d in s["docs"] if os.path.exists(os.path.join(ROOT, d))]
        # the brain's and the view's own rows are not asked whether they name themselves
        own_brain = all(m.startswith("c1600/brain") for m in mods) and bool(mods)
        own_view = s["area"] == "view"
        row = dict(id=s["id"], name=s["name"], area=s["area"], group=s["group"], note=s.get("note", ""),
                   modules=mods, missing=missing, docs=docs, loc=loc, changes=len(touched), tests=len(tests),
                   test_files=tests, switches=switches, verbs=[v for v in s["verbs"] if v in all_verbs],
                   unknown_verbs=[v for v in s["verbs"] if v not in all_verbs],
                   brain=None if own_brain else _hits(s["words"], brain_texts),
                   view=None if own_view else _hits(s["words"], view_texts))
        rows.append(row)
        for m in mods:
            for target in _imports(m):
                other = owner.get(target)
                if other and other != s["id"]:
                    edges[(s["id"], other)] = edges.get((s["id"], other), 0) + 1

    claimed = {v for s in SYSTEMS for v in s["verbs"]}
    return dict(
        built=datetime.date.today().isoformat(),
        branch=_git("rev-parse", "--abbrev-ref", "HEAD"), commit=_git("rev-parse", "--short", "HEAD"),
        days=DAYS, rows=rows,
        edges=[dict(a=a, b=b, n=n) for (a, b), n in sorted(edges.items())],
        unmapped_modules=[m for m in all_modules if m not in owner and _read(m).count("\n") > 5],
        unmapped_verbs=[v for v in all_verbs if v not in claimed],
        turn_order=onto.get("turn_order", {}).get("items", []),
        totals=dict(code=sum(_read(m).count("\n") for m in all_modules),
                    tests=sum(_read(t).count("\n") for t in test_imports), verbs=len(all_verbs)),
    )


def main(argv):
    data = measure()
    if "--json" in argv:
        json.dump(data, sys.stdout, indent=1, ensure_ascii=False)
        return 0
    out = argv[argv.index("--out") + 1] if "--out" in argv else OUT
    page = _read("tools/game_map_page.html").replace("/*DATA*/null", json.dumps(data, ensure_ascii=False).replace("</", "<\\/"))
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as f:
        f.write(page)
    print("wrote", os.path.relpath(out, ROOT), "-", len(data["rows"]), "systems,", len(data["edges"]),
          "links;", len(data["unmapped_modules"]), "modules and", len(data["unmapped_verbs"]),
          "verbs not on the map")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
