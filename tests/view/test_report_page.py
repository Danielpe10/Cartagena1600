# -*- coding: utf-8 -*-
"""The run's report (static/report.html, report.js, written by c1600/server/export_html.py) asks only for elements
it has. Until 2026-12-21 its script set the value of a governor panel the page no longer had: the script stopped
there, and the nine charts after it (treasury, spending, tax, the governor's Gini, money flow, population,
contentment by stratum, the building fund, the convent's) and the price heatmap were never drawn."""
import os
import re

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _read(*path):
    with open(os.path.join(ROOT, *path), encoding="utf-8") as f:
        return f.read()


def test_every_element_the_report_script_asks_for_is_made():
    js = _read("static", "report.js")
    made_by = _read("static", "report.html") + _read("c1600", "server", "export_html.py")   # the page and the HTML built for it
    asked = set(re.findall(r"getElementById\(['\"]([\w-]+)['\"]\)", js))
    made = set(re.findall(r"id=\\?['\"]([\w-]+)", made_by))
    assert asked and not asked - made, sorted(asked - made)


def test_the_governor_read_out_and_live_mode_are_gone():
    """The turn slider's renderTurn shows the governor's figures (metaGov); Live Mode polled a /data route the
    server never had, from a button the page did not have."""
    js, page = _read("static", "report.js"), _read("static", "report.html")
    assert "updateGovPanel" not in js
    assert "liveModeBtn" not in page and "liveModeBtn" not in js
