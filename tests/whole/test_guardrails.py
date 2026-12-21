"""S0 guardrails and fixes F1-F3, F6 (docs/core/SOCIETY_FAITH_INQUISITION.md)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, ROOT)

from c1600.sim import glossary
from c1600.sim import chronicle
from c1600.sim import events
from c1600.systems import residencia
from c1600.brain import cerebro_cartagena as cb


def test_scrub_removes_accusations_lineage_casta_and_insults():
    for bad in ["Ese judío de enfrente miente.", "Son cristianos nuevos.", "Los negros del muelle no cargan.",
                "Es un hereje.", "Aquella casa es de mala sangre.", "Perros todos.", "El mulato del almacén.",
                "Los indios no traen maíz."]:
        text, n = glossary.scrub(bad)
        assert n == 1 and text == "", bad


def test_scrub_keeps_ordinary_business():
    for ok in ["El paño negro se vende bien; la tinta negra escasea.", "Mantengo la ropa a 27 pesos.",
               "La flota de las Indias llega a la bahía.", "Bajo el precio de la harina a 4 pesos."]:
        assert glossary.scrub(ok) == (ok, 0), ok


def test_scrub_keeps_the_clean_sentences_of_a_mixed_line():
    text, n = glossary.scrub("Subo la ropa a 28 pesos. Ese marrano miente. La flota llega.")
    assert n == 1 and text == "Subo la ropa a 28 pesos. La flota llega."


def test_the_brain_applies_the_guard_to_speech():
    text, fixes = cb.fill_and_lint("Subo la ropa a {1}. Ese judaizante de enfrente miente.", ["28 pesos"])
    assert text == "Subo la ropa a 28 pesos." and fixes >= 1


def test_the_rule_is_in_the_prompt_for_houses_and_governor():
    src = open(os.path.join(ROOT, "c1600", "brain", "cerebro_cartagena.py"), encoding="utf-8").read()
    assert src.count("_glossary().SPEECH_RULE") == 2


def test_chronicle_has_no_graphic_lines():
    graphic = ("tortura", "tormento", "hoguera", "quemad", "descuartiz", "azote", "ahorcad", "sangr")
    for line in chronicle.WORLD_ES.values():
        assert not any(g in line.lower() for g in graphic), line


def test_holy_office_no_longer_fines_price_fixing():                       # F1
    names = [e.name for _, e in events.EVENT_TABLE]
    assert "Inquisition Investigation" not in names and "Governor's Visita" in names
    assert "Governor's Visita" in chronicle.WORLD_ES


def test_retired_enslaved_gauge():                                           # F3
    for page in ("c1600/server/export_html.py", "c1600/server/play_server.py", "static/game.html", "static/game.js", "static/report.html",
                 "static/report.js"):
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        assert "Palenque" not in src and "_esc_" not in src and "escCalma" not in src, page
        assert "Fuerza Cautiva" not in src and "BENKOS" not in src, page


def test_no_gauge_or_rule_is_made_of_people_off_the_payroll():               # E10
    for page in ("c1600/server/export_html.py", "c1600/server/play_server.py", "static/game.html", "static/game.js", "static/report.html",
                 "static/report.js"):
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        assert "trabCalma" not in src and "_trab_calma" not in src, page
        assert "Desempleo" not in src and "sin trabajo" not in src, page
        assert "Desocupado" not in src and "ociosos" not in src, page        # rewritten as own-account work, 2026-12-04
        assert "Ambulante" not in src, page                                   # renamed Oficial Sin Tienda, 2026-12-04
    from c1600.sim import config
    assert not hasattr(config, "FARM_LABOUR_SURPLUS_THRESHOLD")


def test_governors_are_fictional():                                          # F6
    real = {"Jerónimo de Zuazo", "García Girón", "Pedro de Acuña", "Diego Fernández de Velasco", "Francisco de Murga"}
    assert not real & set(residencia.NAMES) and len(residencia.NAMES) == 10


def test_run_turn_is_no_longer_than_before_the_contracts_slice():           # K10; QA 2026-12-04, finding 9
    """New work goes into its module (obras, muralla, town), not into engine.run_turn: it may not
    grow past its length at 48a3ef4, 1,016 lines counted by the parser. Phase 5 of PARTITION_PLAN.md cuts it into
    named methods, and the bound follows each cut down (2026-12-21: 844, then 91). A new step is one call here and a
    method below it; raise the bound by its line in the same pull request."""
    import ast
    src = open(os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))), "c1600/sim/engine.py"), encoding="utf-8").read()
    fn = next(n for n in ast.walk(ast.parse(src)) if isinstance(n, ast.FunctionDef) and n.name == "run_turn")
    assert fn.end_lineno - fn.lineno + 1 <= 91


def test_code_names_the_branch_of_a_document_it_cites_from_another_branch():   # definitions note 10, 2026-12-04
    """A document cited in the code that is not in this tree is named with its branch,
    'docs/X.md (branch b)', so a reader knows where to find it."""
    import re
    missing = []
    filed = {f for _d, _dirs, fs in os.walk(os.path.join(ROOT, "docs")) for f in fs}     # documents are filed by area
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if not x.startswith((".", "_")) and x not in ("logs", "runs", "__pycache__", "node_modules")]
        for f in files:
            if not f.endswith(".py"):
                continue
            path = os.path.join(d, f)
            src = open(path, encoding="utf-8", errors="replace").read()
            for m in re.finditer(r"(?:docs/)?\b([A-Z][A-Z0-9_]*(?:-[0-9]+)*[A-Za-z0-9_-]*\.md)\b", src):
                name = m.group(1)
                if name in filed or os.path.exists(os.path.join(ROOT, name)):
                    continue
                if not src[m.end():m.end() + 9].startswith(" (branch "):
                    missing.append("{}: {}".format(os.path.relpath(path, ROOT), name))
    assert not missing, missing


def test_the_contentment_of_the_city_has_one_name():                             # C6, 2026-12-04
    """English "contentment", Spanish "contento", wherever people or agents read it."""
    for page in ("c1600/server/export_html.py", "c1600/server/play_server.py", "c1600/server/spectate.py", os.path.join("static", "spectate.html"),
                 "static/game.html", "static/game.js", "static/report.html", "static/report.js"):   # the pages, since 2026-12-21
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        for old in ("Felicidad", "felicidad", "Satisfacción", "satisfacción", "Satisf:", "Ánimo", "ánimo"):
            assert old not in src, (page, old)
        for old in ("Estrato", "estrato", "Estament", "Vueltas", " pesos"):   # calidad, turno, PoE on the pages (C6)
            assert old not in src, (page, old)
    brief = open(os.path.join(ROOT, "c1600", "brain", "cerebro_cartagena.py"), encoding="utf-8").read()
    assert "Mood of the city" not in brief and "Contentment of the city" in brief


ROOT_MODULES = {    # the repository root is closed to new modules (docs/project/STRUCTURE.md, 2026-12-05)
    "play_server.py",   # the command everyone knows; it runs c1600/server/play_server.py
}


def test_no_new_module_at_the_repository_root():
    """A new module goes in the folder its layer will have in phase 1 of docs/project/STRUCTURE.md.
    Moving one out of the root is fine: remove it from ROOT_MODULES."""
    here = {f for f in os.listdir(ROOT) if f.endswith(".py")}
    assert not here - ROOT_MODULES, "new module at the root: " + ", ".join(sorted(here - ROOT_MODULES))
