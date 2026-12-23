# -*- coding: utf-8 -*-
"""tools/build_ontology.py -- one vocabulary file for the simulation side.

Writes studio/ontology.json FROM THE CODE. Never edit that file by hand: change
the code it names in "defined_in", then run

    python tools/build_ontology.py            # rewrite studio/ontology.json
    python tools/build_ontology.py --check    # exit 1 if the file is out of date

tests/whole/test_ontology.py runs the check and the cross-file consistency rules, so the
vocabulary cannot drift between the simulation, the agent brain and the studio.

Spanish label policy: `label_es` is the game UI's name (play_server.GOOD_NAMES),
`spoken_es` is the short lowercase form the agent brain uses in speech.
"""
import ast, json, os, re, sys
import functools

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
OUT = os.path.join(ROOT, "studio", "ontology.json")

from c1600.sim import config
from c1600.sim import resources as R
from c1600.sim import ledger
from c1600.map import city_map
from c1600.brain import cerebro_cartagena as brain
from c1600.houses.profile import ARCHETYPE_PRESETS


_ADDS = ("append", "extend", "insert", "add", "update", "setdefault", "pop", "popitem", "clear", "remove", "discard")


def _written_in_functions(tree) -> set:
    """Module-level names a function writes into: NAME[k] = v, del NAME[k], NAME.update(...), NAME.append(...)."""
    out = set()
    for fn in [n for n in ast.walk(tree) if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef))]:
        for n in ast.walk(fn):
            targets = n.targets if isinstance(n, (ast.Assign, ast.Delete)) else [n.target] if isinstance(n, ast.AugAssign) else []
            for t in targets:
                if isinstance(t, ast.Subscript) and isinstance(t.value, ast.Name):
                    out.add(t.value.id)
            if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr in _ADDS \
                    and isinstance(n.func.value, ast.Name):
                out.add(n.func.value.id)
    return out


def _empty(v) -> bool:
    """An empty list, dict or set written at module level: state that code fills, whatever its name's case."""
    if isinstance(v, (ast.List, ast.Set, ast.Tuple)) and not isinstance(v, ast.Tuple):
        return not v.elts
    if isinstance(v, ast.Dict):
        return not v.keys
    return isinstance(v, ast.Call) and getattr(v.func, "id", "") in ("dict", "set", "list") and not v.args and not v.keywords


def _literal_from_source(path, name):
    """Read a module-level dict literal without importing the module (flask)."""
    tree = ast.parse(open(os.path.join(ROOT, path), encoding="utf-8").read())
    for node in tree.body:
        if isinstance(node, ast.Assign) and any(getattr(t, "id", None) == name for t in node.targets):
            return ast.literal_eval(node.value)
    raise KeyError(f"{name} not found in {path}")


def _regex_from_source(path, pattern):
    return re.findall(pattern, open(os.path.join(ROOT, path), encoding="utf-8").read())


# --------------------------------------------------------------------------- the systems map
# Read from the source with ast, never by running a turn: what the engine holds,
# the order a turn calls it in, who writes each key of the turn log, and the state
# that lives outside the engine. No line numbers, so that an edit elsewhere in a
# file does not change this section.
STATE_MODULES = ["c1600/sim/engine.py", "c1600/orders/agent_actions.py", "c1600/systems/market.py", "c1600/sim/ledger.py", "c1600/systems/town.py", "c1600/systems/governor.py", "c1600/systems/gremios.py",
                 "c1600/systems/petitions.py", "c1600/systems/messages.py", "c1600/systems/politics.py", "c1600/systems/cabildo.py", "c1600/systems/intel.py", "c1600/systems/people.py", "c1600/systems/relations.py",
                 "c1600/systems/residencia.py", "c1600/sim/events.py", "c1600/systems/fleet.py", "c1600/systems/world.py", "c1600/houses/player.py", "c1600/systems/trade_policy.py", "c1600/sim/chronicle.py",
                 "c1600/houses/base.py", "c1600/houses/casa.py", "c1600/houses/merchant.py", "c1600/houses/profile.py", "c1600/houses/dye_importer.py",
                 "c1600/buildings/base.py", "c1600/buildings/farm.py", "c1600/buildings/mill.py", "c1600/buildings/workshop.py",
                 "c1600/buildings/bodega.py", "c1600/buildings/housing.py", "c1600/brain/cerebro_cartagena.py", "c1600/brain/house_memory.py"]


@functools.lru_cache(maxsize=None)
def _tree(path):
    """A source file parsed, once: the systems map asks for the same files some two thousand times, and parsing them
    each time was 50 of the check's 57 seconds (measured 2026-12-21). Nobody changes a tree they are given."""
    with open(os.path.join(ROOT, path), encoding="utf-8") as fh:
        return ast.parse(fh.read())


def _self_attrs(node) -> list:
    """Names X in every `self.X` under node, in order of first appearance."""
    seen = []
    for n in ast.walk(node):
        if isinstance(n, ast.Attribute) and isinstance(n.value, ast.Name) and n.value.id == "self" and n.attr not in seen:
            seen.append(n.attr)
    return seen


def _engine_files() -> list:
    """engine.py, then the file of each base class of SimEngine in the package: the groups of steps moved out of
    engine.py with their lines as they were (sea_trade.py, reporter.py; PARTITION_PLAN.md, phase 5). Their methods
    are the engine's own, for this map as for Python."""
    cls = next(n for n in _tree("c1600/sim/engine.py").body if isinstance(n, ast.ClassDef) and n.name == "SimEngine")
    homes = _class_homes()
    return ["c1600/sim/engine.py"] + [homes[b.id] for b in cls.bases if isinstance(b, ast.Name) and b.id in homes]


def _engine_methods() -> dict:
    """Every method of SimEngine by name, its base classes' too (a method of SimEngine's own wins, as in Python), in
    the order a turn reaches them: run_turn, then each method the first time a call from run_turn leads to it (the
    calls in the order they are written), then the methods a turn never calls, by name. The order says which method
    is named the first to write a key of the turn log; it does not hang on which file a method is in, so moving a
    group of steps out of engine.py changes nothing here (PARTITION_PLAN.md, phase 5)."""
    found = {}
    for path in _engine_files():
        for n in _tree(path).body:
            if isinstance(n, ast.ClassDef) and (n.name == "SimEngine" or path != "c1600/sim/engine.py"):
                for m in n.body:
                    if isinstance(m, ast.FunctionDef):
                        found.setdefault(m.name, m)
    out = {}

    def reach(name):
        if name in out or name not in found:
            return
        out[name] = found[name]
        calls = [c for c in ast.walk(found[name]) if isinstance(c, ast.Attribute) and isinstance(c.value, ast.Name)
                 and c.value.id == "self" and c.attr in found]
        for c in sorted(calls, key=lambda c: (c.lineno, c.col_offset)):
            reach(c.attr)
    reach("run_turn")
    for name in sorted(found):
        out.setdefault(name, found[name])
    return out


def _all_modules() -> list:
    """Every module of the game package, as a path from the root with forward slashes."""
    out = []
    for d, _, files in os.walk(os.path.join(ROOT, "c1600")):
        out += [os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, "/") for f in files if f.endswith(".py")]
    return sorted(out)


def _class_homes() -> dict:
    """Class name -> the file that defines it, over the whole package."""
    homes = {}
    for path in _all_modules():
        for n in _tree(path).body:
            if isinstance(n, ast.ClassDef):
                homes.setdefault(n.name, path)
    return homes


def _functions(tree):
    """(name, node) for every module-level function and every method, a method named Class.method."""
    for n in tree.body:
        if isinstance(n, ast.FunctionDef):
            yield n.name, n
        elif isinstance(n, ast.ClassDef):
            for m in n.body:
                if isinstance(m, ast.FunctionDef):
                    yield "{}.{}".format(n.name, m.name), m


def _engine_imports() -> dict:
    """Alias -> module path, for `from c1600.x import y as _y` in engine.py."""
    out = {}
    for n in _tree("c1600/sim/engine.py").body:
        if isinstance(n, ast.ImportFrom) and (n.module or "").startswith("c1600"):
            for a in n.names:
                path = "{}/{}.py".format(n.module.replace(".", "/"), a.name)
                if os.path.exists(os.path.join(ROOT, path)):
                    out[a.asname or a.name] = path
    return out


def systems_map() -> dict:
    methods, homes = _engine_methods(), _class_homes()

    # what the engine holds: self.X = SomeClass(...) in __init__, also through a module
    # (_laurels.Ledgers()), a class method (PlayerDirectives.default()), a function whose
    # return is annotated with a class (_censos.found() -> CensoBook), or an `a if c else None`.
    aliases = _engine_imports()

    def made(value, home=None):
        """(class, file) a call makes, else None."""
        if isinstance(value, ast.IfExp):
            return made(value.body, home) or made(value.orelse, home)
        if not isinstance(value, ast.Call):
            return None
        f = value.func
        if isinstance(f, ast.Name):
            if home and any(isinstance(c, ast.ClassDef) and c.name == f.id for c in _tree(home).body):
                return f.id, home
            return (f.id, homes[f.id]) if f.id in homes else None
        if isinstance(f, ast.Attribute) and isinstance(f.value, ast.Name):
            mod = aliases.get(f.value.id)
            if mod:
                for n in _tree(mod).body:
                    if isinstance(n, ast.ClassDef) and n.name == f.attr:
                        return f.attr, mod
                    if (isinstance(n, ast.FunctionDef) and n.name == f.attr and isinstance(n.returns, ast.Name)
                            and n.returns.id in homes):
                        return n.returns.id, homes[n.returns.id]
            if f.value.id in homes:
                return f.value.id, homes[f.value.id]
        return None

    books = {}
    for n in ast.walk(methods["__init__"]):
        if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            got = made(n.value)
            for t in targets:
                if (got and isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"
                        and t.attr not in books):
                    books[t.attr] = {"class": got[0], "defined_in": got[1]}
    # a book another of the engine's methods puts on it (self.player = PlayerCasa(...) in add_player)
    for mname, m in methods.items():
        if mname == "__init__":
            continue
        for n in ast.walk(m):
            if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
                got = made(n.value)
                for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                    if (got and isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self"
                            and t.attr not in books):
                        books[t.attr] = {"class": got[0], "defined_in": got[1], "attached": "by engine.{}()".format(mname)}
    # a book its own module puts on the engine the first time it is asked for (sim.X = Book())
    for path in _all_modules():
        if path in _engine_files():
            continue
        for fname, fn in _functions(_tree(path)):
            for n in ast.walk(fn):
                if not isinstance(n, ast.Assign):
                    continue
                got = made(n.value, path)
                for t in n.targets:
                    if (got and isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "sim"
                            and t.attr not in books):
                        books[t.attr] = {"class": got[0], "defined_in": got[1],
                                         "attached": "on first use, by {} {}()".format(path, fname)}

    # the order of a turn: first call of each self.<book>.<method>() and each self._step() in run_turn
    order = []
    calls = [n for n in ast.walk(methods["run_turn"]) if isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute)]
    for n in sorted(calls, key=lambda c: (c.lineno, c.col_offset)):
        f = n.func
        if isinstance(f.value, ast.Attribute) and isinstance(f.value.value, ast.Name) and f.value.value.id == "self" \
                and f.value.attr in books:
            step = "{}.{}".format(f.value.attr, f.attr)
        elif isinstance(f.value, ast.Name) and f.value.id == "self" and f.attr in methods:
            step = "engine.{}".format(f.attr)
        else:
            continue
        if step not in order:
            order.append(step)

    # who writes each key of the turn log. A key is often made empty and filled later in the
    # turn, so every statement that writes it counts: turn_log[key] = ..., turn_log[key][x] = ...,
    # and turn_log[key].append(...) and the like.
    held = set(books)
    for n in ast.walk(methods["__init__"]):
        if isinstance(n, (ast.Assign, ast.AnnAssign)):
            for t in (n.targets if isinstance(n, ast.Assign) else [n.target]):
                if isinstance(t, ast.Attribute) and isinstance(t.value, ast.Name) and t.value.id == "self":
                    held.add(t.attr)

    def log_key(node):
        """The key when node is turn_log["key"] or something reached through it, else None."""
        while isinstance(node, (ast.Subscript, ast.Attribute, ast.Call)):
            if (isinstance(node, ast.Subscript) and isinstance(node.value, ast.Name) and node.value.id == "turn_log"
                    and isinstance(node.slice, ast.Constant)):
                return node.slice.value
            node = node.func if isinstance(node, ast.Call) else node.value
        return None

    keys = {}
    def note(key, value, where, engine=True):
        if engine:
            entry = keys.setdefault(key, {"set_in": "engine." + where, "from": []})
            for a in _self_attrs(value):
                if a in held and a not in entry["from"]:
                    entry["from"].append(a)
        elif key not in keys:                    # a key only a system module writes
            keys[key] = {"set_in": where, "from": []}
        else:                                    # another writer of the key: its module, once
            mod = where.split(" ")[0]
            if not keys[key]["set_in"].startswith(mod):
                also = keys[key].setdefault("also_set_in", [])
                if mod not in also:
                    also.append(mod)

    def scan(m, name, engine=True):
        writes = [x for x in ast.walk(m) if isinstance(x, (ast.Assign, ast.AnnAssign, ast.AugAssign, ast.Expr))]
        for n in sorted(writes, key=lambda x: (x.lineno, x.col_offset)):
            if isinstance(n, ast.Expr):
                if isinstance(n.value, ast.Call) and log_key(n.value.func) is not None:
                    note(log_key(n.value.func), n.value, name, engine)
                continue
            if n.value is None:
                continue
            targets = n.targets if isinstance(n, ast.Assign) else [n.target]
            for t in targets:
                if isinstance(t, ast.Name) and t.id == "turn_log" and isinstance(n.value, ast.Dict):
                    for k, v in zip(n.value.keys, n.value.values):
                        if isinstance(k, ast.Constant):
                            note(k.value, v, name, engine)
                elif log_key(t) is not None:
                    note(log_key(t), n.value, name, engine)
        for n in ast.walk(m):                    # turn_log.setdefault("key", ...): the key is written through what it returns
            if (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "setdefault"
                    and isinstance(n.func.value, ast.Name) and n.func.value.id == "turn_log"
                    and n.args and isinstance(n.args[0], ast.Constant)):
                note(n.args[0].value, n, name, engine)
    for name, m in methods.items():
        scan(m, name)
    # keys the systems write into the log they are handed (abasto, agua, fiel, muralla, ...)
    for path in _all_modules():
        if path not in _engine_files():
            for fname, fn in _functions(_tree(path)):
                scan(fn, "{} {}()".format(path, fname), engine=False)

    # state outside the engine
    saved = open(os.path.join(ROOT, "c1600/sim/worldstate.py"), encoding="utf-8").read() if os.path.exists(os.path.join(ROOT, "c1600/sim/worldstate.py")) else ""
    engine_src = open(os.path.join(ROOT, "c1600/sim/engine.py"), encoding="utf-8").read()
    each_turn = "\n".join(ast.get_source_segment(engine_src, methods[m]) or "" for m in ("run_turn", "_use_counters") if m in methods)

    def put_back_by(name, setters):
        """Who sets this state again for a world: a text search for its name, or for a call of a
        function of its module that rebinds it (ledger.use, merchant.use_ids)."""
        marks = [name] + [".{}(".format(f) for f in setters]
        who = []
        if any(x in saved for x in marks):
            who.append("worldstate.py on load")
        if any(x in each_turn for x in marks):
            who.append("the engine, each turn")
        return who
    mutable = (ast.Dict, ast.List, ast.Set, ast.DictComp, ast.ListComp, ast.SetComp)
    state = {}
    for path in STATE_MODULES:
        if not os.path.exists(os.path.join(ROOT, path)):
            continue
        tree, found = _tree(path), {}
        rebound = sorted({name for n in ast.walk(tree) if isinstance(n, ast.Global) for name in n.names})
        written = _written_in_functions(tree)
        setters = {}
        for fn in [n for n in tree.body if isinstance(n, ast.FunctionDef)]:
            for g in [n for n in ast.walk(fn) if isinstance(n, ast.Global)]:
                for name in g.names:
                    setters.setdefault(name, []).append(fn.name)
        for n in tree.body:
            if isinstance(n, (ast.Assign, ast.AnnAssign)) and n.value is not None:
                targets = n.targets if isinstance(n, ast.Assign) else [n.target]
                for t in targets:
                    if not isinstance(t, ast.Name):
                        continue
                    env = any(isinstance(x, ast.Attribute) and x.attr == "environ" for x in ast.walk(n.value))
                    call = isinstance(n.value, ast.Call) and getattr(n.value.func, "id", "") in ("dict", "set", "list")
                    if t.id in rebound:
                        found[t.id] = "rebound by a function (global)"
                    elif env:
                        found[t.id] = "read from the environment when the module loads"
                    elif (isinstance(n.value, mutable) or call) and not t.id.isupper() and not t.id.strip("_").isupper():
                        found[t.id] = "a table that code adds to"
                    elif _empty(n.value) or (t.id in written and (isinstance(n.value, mutable) or call)):
                        # upper case, but empty (DECISION_LISTENERS) or written by a function (_PROJ): a constant is
                        # neither (QA 2026-12-21, books-l0 F10 and round 2, N7)
                        found[t.id] = "a table that code adds to"
            elif isinstance(n, ast.ClassDef):
                for c in n.body:
                    if isinstance(c, (ast.Assign, ast.AnnAssign)):
                        for t in (c.targets if isinstance(c, ast.Assign) else [c.target]):
                            if isinstance(t, ast.Name) and t.id.endswith("_counter"):
                                found["{}.{}".format(n.name, t.id)] = "a counter on the class"
        if found:
            state[path] = {k: {"kind": v, "put_back_by": put_back_by(k, setters.get(k, []))} for k, v in sorted(found.items())}

    return {
        "engine_holds": {"defined_in": "c1600/sim/engine.py SimEngine.__init__ (self.X = Class(...)), and a book a "
                                       "system module attaches on first use (sim.X = Class(...)) or another engine "
                                       "method sets (add_player), with 'attached'",
                         "items": books},
        "turn_order": {"defined_in": "c1600/sim/engine.py SimEngine.run_turn, first call of each step, in source order",
                       "items": order},
        "turn_log_keys": {"defined_in": "c1600/sim/engine.py: the turn_log dict and every turn_log[key] = ...; "
                                        "a key a system module writes into the log it is handed is set_in that "
                                        "module, and 'also_set_in' names other modules that write a key; a write "
                                        "counts when it goes through the name turn_log (=, [key] =, .append, "
                                        ".setdefault), not through another name; "
                                        "'from' lists what the engine holds that is read where the key is written "
                                        "(directly; a value passed through a local name is not followed)",
                          "items": keys},
        "state_outside_the_engine": {
            "defined_in": "module-level and class-level state in the simulation and the brain. A world saved by "
                          "worldstate.py resumes exactly only if what matters here is saved or set again; "
                          "'put_back_by' says who sets it again for a world (empty: nobody). It is a text search, "
                          "a hint for review and not a proof",
            "items": state},
    }


def build() -> dict:
    ui_names = _literal_from_source("c1600/server/play_server.py", "GOOD_NAMES")
    stage_of, chain_of = {}, {}
    for c in R.CHAINS:
        for stage, good in (("raw", c.raw), ("intermediate", c.intermediate), ("finished", c.finished)):
            stage_of.setdefault(good, stage); chain_of.setdefault(good, c.name)

    goods = {}
    for g in R.RESOURCES:
        goods[g] = {
            "label_es":   ui_names.get(g),
            "spoken_es":  brain.GOOD_ES.get(g),
            "base_price": R.BASE_PRICES[g],
            "chain":      chain_of.get(g),
            "stage":      stage_of.get(g, "import"),
            "era_from":   R.good_era(g),
            "made_locally_from": R.producer_era(g) if g in chain_of else None,
            "crown_buys": g in config.CROWN_BUYS,
        }

    chains = {c.name: {"label_es": c.label, "raw": c.raw, "intermediate": c.intermediate,
                       "finished": c.finished, "era_from": max(R.producer_era(x) for x in (c.raw, c.intermediate, c.finished))} for c in R.CHAINS}

    stage_key = {"farm": "raw", "mill": "intermediate", "workshop": "finished"}
    building_kinds = {}
    for btype, key in stage_key.items():
        for c in R.CHAINS:
            good = getattr(c, key)
            if btype != "farm" and c.intermediate == c.raw:      # a one-stage chain (water): a farm and nothing after it
                continue
            building_kinds[f"{btype}:{c.name}"] = {
                "building_type": btype, "chain": c.name, "makes": good,
                "name_es": (R.place_es(btype, c.name) or (None,))[0],      # what a house reads and may write in an order
                "era_from": R.producer_era(good),
                "wages_go_to": config.WAGE_STRATUM_BY_BUILDING.get(btype, "poor"),
            }
    building_kinds["bodega"]   = {"building_type": "bodega", "chain": None, "makes": None, "era_from": R.ERAS[0], "wages_go_to": "poor"}
    building_kinds["merchant"] = {"building_type": None, "chain": None, "makes": None, "era_from": R.ERAS[0], "wages_go_to": "poor"}

    archetypes = {}
    for a in sorted(set(ARCHETYPE_PRESETS) | set(brain.PERSONAS)):
        archetypes[a] = {
            "sprite_kind":  brain.SPRITE_KIND.get(a),
            "has_persona":  a in brain.PERSONAS,
            "is_house_preset": a in ARCHETYPE_PRESETS,
        }

    from c1600.orders import agent_actions
    verbs = {v: dict(d) for v, d in agent_actions.VERBS.items()}
    zones = sorted(v for k, v in vars(city_map).items() if k.startswith("ZONE_") and isinstance(v, str))
    errands = sorted(set(_regex_from_source("c1600/server/spectate.py", r'out\[name\] = \("(\w+)"')))

    return {
        "about": "GENERATED by tools/build_ontology.py from the code. Do not edit. "
                 "Each section names the file that defines it.",
        "eras": {"values": list(R.ERAS), "blended": None, "defined_in": "c1600/sim/resources.py ERAS, GOOD_ERA_FROM"},
        "goods": {"defined_in": "c1600/sim/resources.py RESOURCES/BASE_PRICES; labels play_server.GOOD_NAMES, cerebro GOOD_ES", "items": goods},
        "chains": {"defined_in": "c1600/sim/resources.py CHAINS", "items": chains},
        "building_kinds": {"defined_in": "c1600/buildings/ + c1600/sim/resources.py CHAINS; era resources.building_era", "items": building_kinds},
        "archetypes": {"defined_in": "c1600/houses/profile.py ARCHETYPE_PRESETS; cerebro PERSONAS, SPRITE_KIND", "items": archetypes},
        "strata": {"defined_in": "c1600/sim/ledger.py STRATA; shares config.STRATA_*_SHARE",
                   "items": {"poor": {"label_es": "pobres", "share": config.STRATA_POOR_SHARE},
                             "middle": {"label_es": "medios", "share": config.STRATA_MIDDLE_SHARE},
                             "high": {"label_es": "élite", "share": config.STRATA_HIGH_SHARE}}},
        "outside_accounts": {"defined_in": "c1600/sim/ledger.py",
                             "items": {ledger.EXTERIOR: {"label_es": "puertos extranjeros"},
                                       ledger.CORONA: {"label_es": "la Corona"},
                                       ledger.CAMPO: {"label_es": "el campo"}}},
        "who_gets_paid": {"defined_in": "c1600/sim/config.py PAY_STRATUM, WAGE_STRATUM_BY_BUILDING",
                          "items": dict(config.PAY_STRATUM, **{f"wages:{k}": v for k, v in config.WAGE_STRATUM_BY_BUILDING.items()})},
        "trade_parties": {"defined_in": "c1600/systems/market.py TradeRecord.buyer/seller (besides house names)",
                          "items": ["TOWN", "MERCADO", "ENDOWMENT", "IMPORT", "STOCK", "CORONA"]},
        "ports": {"defined_in": "c1600/sim/resources.py PORT_ERA_FROM; config.EXPORT_PORTS; c1600/systems/world.py",
                  "items": {p: {"era_from": e, "label_es": config.EXPORT_PORTS.get(p, {}).get("label")}
                            for p, e in R.PORT_ERA_FROM.items()}},
        "order_verbs": {"defined_in": "c1600/orders/agent_actions.py VERBS (parser, gates and the prompt grammar are built from it)",
                        "gates": list(agent_actions.GATES), "items": verbs},
        "moods": {"defined_in": "c1600/brain/cerebro_cartagena.py MOODS", "items": list(brain.MOODS)},
        "zones": {"defined_in": "c1600/map/city_map.py ZONE_*", "items": zones},
        "errands": {"defined_in": "c1600/server/spectate.py _errands", "items": errands},
        "scenarios": {"defined_in": "c1600/sim/config.py SCENARIO_CONFIGS",
                      "items": {k: {"era": v.get("era"), "population": v["population"]} for k, v in config.SCENARIO_CONFIGS.items()}},
        **systems_map(),
        **code_layout(),
    }


def _module_imports():
    """Every c1600 module, its first docstring line, and the c1600 modules it imports (read with ast)."""
    mods = {}
    for d, _, files in os.walk(os.path.join(ROOT, "c1600")):
        for f in sorted(files):
            if not f.endswith(".py"):
                continue
            path = os.path.join(d, f)
            rel = os.path.relpath(path, ROOT).replace(os.sep, "/")
            name = rel[:-3].replace("/", ".")
            name = name[:-len(".__init__")] if name.endswith(".__init__") else name
            tree = ast.parse(open(path, encoding="utf-8").read())
            doc = (ast.get_docstring(tree) or "").strip().split("\n")[0]
            used = set()
            typing_only = {id(x) for i in ast.walk(tree) if isinstance(i, ast.If)
                           and getattr(i.test, "id", getattr(i.test, "attr", None)) == "TYPE_CHECKING"
                           for b in i.body for x in ast.walk(b)}
            for n in ast.walk(tree):
                if id(n) in typing_only:          # imports for type hints only: not a call at run time
                    continue
                if isinstance(n, ast.ImportFrom) and n.module and (n.module == "c1600" or n.module.startswith("c1600.")):
                    for a in n.names:
                        full = n.module + "." + a.name
                        sub = os.path.join(ROOT, *full.split("."))
                        used.add(full if (os.path.exists(sub + ".py") or os.path.isdir(sub)) else n.module)
                elif isinstance(n, ast.Import):
                    used |= {a.name for a in n.names if a.name.startswith("c1600.")}
            mods[name] = {"file": rel, "about": doc, "imports": sorted(used - {name})}
    return dict(sorted(mods.items()))


def code_layout():
    """Where the code lives and which layer may call which (docs/project/STRUCTURE.md, c1600.LAYERS)."""
    import c1600
    rank = {name: i for i, (name, _, _) in enumerate(c1600.LAYERS)}
    mods = _module_imports()
    packages = {}
    between = {}
    for m, d in mods.items():
        pkg = ".".join(m.split(".")[:2])
        packages.setdefault(pkg, {})[m] = {"file": d["file"], "layer": c1600.layer_of(m), "about": d["about"]}
        for t in d["imports"]:
            a, b = c1600.layer_of(m), c1600.layer_of(t)
            if a != b:
                between[f"{a} -> {b}"] = between.get(f"{a} -> {b}", 0) + 1
    return {"code_layout": {
        "defined_in": "c1600/__init__.py LAYERS, LAYER_EXCEPTIONS; the package tree (docs/project/STRUCTURE.md)",
        "rule": "a module imports modules of its own layer or a lower one; an import that goes up is listed in exceptions",
        "layers": [{"name": n, "rank": rank[n], "what": w, "members": list(ms)} for n, w, ms in c1600.LAYERS],
        "exceptions": [{"from": a, "to": b, "why": why} for (a, b), why in sorted(c1600.LAYER_EXCEPTIONS.items())],
        "imports_between_layers": dict(sorted(between.items())),
        "packages": packages,
        "outside_the_package": {
            "play_server.py": "the root's one module: runs c1600/server/play_server.py as the program",
            "runs/main.py": "the old console entry point",
            "tools/": "scripts people run; the game imports none, except tools/art/ashes.py (two spectator routes) and tools/maps/build_map.py (real_map.py)",
            "tests/": "pytest; tests/golden/ the golden run",
            "static/": "what the browser loads (served from the repository root)",
            "studio/": "the art studio: the world's look as data, maps, this file",
            "docs/": "design documents, rulings (DECISIONS.md), the document map (README.md); flat",
            "crew/, .claude/agents/": "the crew's rules and briefs"}}}


def layer_problems() -> list:
    import c1600
    rank = {name: i for i, (name, _, _) in enumerate(c1600.LAYERS)}
    out, seen = [], set()
    for m, d in _module_imports().items():
        for t in d["imports"]:
            if rank[c1600.layer_of(t)] > rank[c1600.layer_of(m)]:
                seen.add((m, t))
                if (m, t) not in c1600.LAYER_EXCEPTIONS:
                    out.append(f"{m} ({c1600.layer_of(m)}) imports {t} ({c1600.layer_of(t)}), a higher layer: "
                               f"move the code, or list the import in c1600.LAYER_EXCEPTIONS with its reason")
    for k in set(c1600.LAYER_EXCEPTIONS) - seen:
        out.append(f"c1600.LAYER_EXCEPTIONS lists {k[0]} -> {k[1]}, which no longer happens: remove it")
    return out


def problems(onto: dict) -> list:
    """Cross-file rules. Empty list = the vocabulary agrees everywhere."""
    out = list(layer_problems())
    for g, d in onto["goods"]["items"].items():
        if not d["label_es"]:  out.append(f"good {g}: no UI name in play_server.GOOD_NAMES")
        if not d["spoken_es"]: out.append(f"good {g}: no spoken name in cerebro GOOD_ES")
    for g in set(brain.GOOD_ES) - set(R.RESOURCES):
        out.append(f"cerebro GOOD_ES has '{g}', which is not a simulation good")
    for a, d in onto["archetypes"]["items"].items():
        if d["is_house_preset"] and not (d["has_persona"] and d["sprite_kind"]):
            out.append(f"archetype '{a}': house preset without persona or sprite kind")
    chars = json.load(open(os.path.join(ROOT, "static", "characters.json"), encoding="utf-8")).get("kinds", [])
    for a, d in onto["archetypes"]["items"].items():
        if d["sprite_kind"] and chars and d["sprite_kind"] not in chars:
            out.append(f"archetype '{a}': sprite kind '{d['sprite_kind']}' not in static/characters.json")
    prompt_verbs = set(re.findall(r"\b([A-Z]{3,12})\b", brain.action_grammar()))   # 12: OVERCHARGE has 10 letters
    if prompt_verbs != set(onto["order_verbs"]["items"]):
        out.append(f"order verbs differ: table {sorted(onto['order_verbs']['items'])} vs prompt {sorted(prompt_verbs)}")
    world = json.load(open(os.path.join(ROOT, "studio", "world.json"), encoding="utf-8")).get("house_buildings", {})
    listed = {k for k in world if k not in ("about", "pending")} | {x for v in world.get("pending", {}).values() for x in v}
    for k in listed - {"farm:*"}:
        if k not in onto["building_kinds"]["items"]:
            out.append(f"studio/world.json lists building kind '{k}', unknown to the simulation")
    return out


def dumps(onto: dict) -> str:
    return json.dumps(onto, ensure_ascii=False, indent=2, sort_keys=False) + "\n"


if __name__ == "__main__":
    onto = build()
    text = dumps(onto)
    for p in problems(onto):
        print("PROBLEM:", p)
    if "--check" in sys.argv:
        current = open(OUT, encoding="utf-8").read() if os.path.exists(OUT) else ""
        if current != text:
            print("studio/ontology.json is out of date: run python tools/build_ontology.py"); sys.exit(1)
        print("ontology up to date"); sys.exit(0)
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text)
    print(f"wrote {OUT}: {len(onto['goods']['items'])} goods, {len(onto['building_kinds']['items'])} building kinds")
