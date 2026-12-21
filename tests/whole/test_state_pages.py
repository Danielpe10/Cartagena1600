"""The core's guides keep up with the code (docs/project/PARTITION_PLAN.md, phase 3).

The first session to start from docs/core/STATE.md (2026-12-21) found the systems the page did not name by
searching the code: the slum sickness, the yellow fever, the Governor's sanitation, the families' deaths, and two
switched-on systems (RETORNO_ON, TIENDAS_ON). So the lists are checked here, both ways:

- every true/false setting at the top of c1600/sim/config.py is named on docs/core/STATE.md;
- every module in c1600/systems has its line in c1600/systems/CLAUDE.md, and every module in c1600/sim in
  c1600/sim/CLAUDE.md;
- a name on those pages that the code no longer has fails too.

A new switch or module gets its line in the same pull request; the failure names what is missing.
"""
import ast
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _read(*parts):
    with open(os.path.join(ROOT, *parts), encoding="utf-8") as f:
        return f.read()


def _config():
    """The names config.py sets at its top level, and which of them are true/false settings."""
    names, switches = set(), set()
    for n in ast.parse(_read("c1600", "sim", "config.py")).body:
        targets = n.targets if isinstance(n, ast.Assign) else [n.target] if isinstance(n, ast.AnnAssign) else []
        for t in targets:
            if isinstance(t, ast.Name):
                names.add(t.id)
                if isinstance(getattr(n, "value", None), ast.Constant) and isinstance(n.value.value, bool):
                    switches.add(t.id)
    return names, switches


# Settings a system keeps in a DEFAULTS table of its own (c1600/sim/CLAUDE.md, "Config is the source of truth").
OWN_DEFAULTS = {"CABILDO_ABASTO_GOODS"}


def _modules(*folder):
    return {f for f in os.listdir(os.path.join(ROOT, *folder)) if f.endswith(".py") and f != "__init__.py"}


def test_every_switch_in_config_is_named_on_the_core_state_page():
    page = _read("docs", "core", "STATE.md")
    _, switches = _config()
    missing = sorted(s for s in switches if "`%s`" % s not in page)
    assert not missing, ("switches in c1600/sim/config.py that docs/core/STATE.md does not name: add a row under "
                         "\"What is built\" (system, switch and default, where it is described): %r" % missing)


def test_a_switch_the_core_state_page_names_is_in_config():
    page = _read("docs", "core", "STATE.md")
    names, _ = _config()
    # The "Switch" column: a backticked upper-case name, or a family of them (`DISEASE_RISK_*`).
    cells = [line.split("|")[2] for line in page.splitlines() if line.startswith("|") and line.count("|") >= 4]
    named = {m for cell in cells for m in re.findall(r"`([A-Z][A-Z0-9_]+\*?)", cell)}

    def known(n):
        if n.endswith("*"):
            return any(x.startswith(n[:-1]) for x in names)
        return n in names or n in OWN_DEFAULTS

    gone = sorted(n for n in named if not known(n))
    assert not gone, "docs/core/STATE.md names settings that c1600/sim/config.py no longer has: %r" % gone


def test_every_system_module_has_its_line():
    text = _read("c1600", "systems", "CLAUDE.md")
    have = _modules("c1600", "systems")
    table = set(re.findall(r"^\| `([a-z_]+\.py)` \|", text, re.M))
    assert table, "the table in c1600/systems/CLAUDE.md was not read"
    assert not have - table, "c1600/systems/CLAUDE.md has no line for: %r" % sorted(have - table)
    assert not table - have, "c1600/systems/CLAUDE.md has a line for files that are gone: %r" % sorted(table - have)


def test_every_sim_module_is_in_the_key_files():
    text = _read("c1600", "sim", "CLAUDE.md")
    have = _modules("c1600", "sim")
    table = set(re.findall(r"^\| `c1600/sim/([a-z_]+\.py)` \|", text, re.M))
    assert not have - table, "c1600/sim/CLAUDE.md's key files do not name: %r" % sorted(have - table)
    assert not table - have, "c1600/sim/CLAUDE.md's key files name files that are gone: %r" % sorted(table - have)
