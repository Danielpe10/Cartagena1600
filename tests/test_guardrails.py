"""S0 guardrails and fixes F1-F3, F6 (docs/SOCIETY_FAITH_INQUISITION.md)."""
import os
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, ROOT)
sys.path.insert(0, os.path.join(ROOT, "cerebro"))

import glossary
import chronicle
import events
import residencia
import cerebro_cartagena as cb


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
    src = open(os.path.join(ROOT, "cerebro", "cerebro_cartagena.py"), encoding="utf-8").read()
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
    for page in ("export_html.py", "play_server.py"):
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        assert "Palenque" not in src and "_esc_" not in src and "escCalma" not in src, page
        assert "Fuerza Cautiva" not in src and "BENKOS" not in src, page


def test_no_gauge_or_rule_is_made_of_people_off_the_payroll():               # E10
    for page in ("export_html.py", "play_server.py"):
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        assert "trabCalma" not in src and "_trab_calma" not in src, page
        assert "Desempleo" not in src and "sin trabajo" not in src, page
        assert "Desocupado" not in src and "ociosos" not in src, page        # rewritten as own-account work, 2026-12-04
        assert "Ambulante" not in src, page                                   # renamed Oficial Sin Tienda, 2026-12-04
    import config
    assert not hasattr(config, "FARM_LABOUR_SURPLUS_THRESHOLD")


def test_governors_are_fictional():                                          # F6
    real = {"Jerónimo de Zuazo", "García Girón", "Pedro de Acuña", "Diego Fernández de Velasco", "Francisco de Murga"}
    assert not real & set(residencia.NAMES) and len(residencia.NAMES) == 10


def test_the_contentment_of_the_city_has_one_name():                             # C6, 2026-12-04
    """English "contentment", Spanish "contento", wherever people or agents read it."""
    for page in ("export_html.py", "play_server.py", "spectate.py", os.path.join("static", "spectate.html")):
        src = open(os.path.join(ROOT, page), encoding="utf-8").read()
        for old in ("Felicidad", "felicidad", "Satisfacción", "satisfacción", "Satisf:", "Ánimo", "ánimo"):
            assert old not in src, (page, old)
        for old in ("Estrato", "estrato", "Estament", "Vueltas", " pesos"):   # calidad, turno, PoE on the pages (C6)
            assert old not in src, (page, old)
    brief = open(os.path.join(ROOT, "cerebro", "cerebro_cartagena.py"), encoding="utf-8").read()
    assert "Mood of the city" not in brief and "Contentment of the city" in brief
