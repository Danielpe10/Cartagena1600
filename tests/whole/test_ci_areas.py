# -*- coding: utf-8 -*-
"""tools/ci_areas.py: which suites a change needs (docs/project/PARTITION_PLAN.md, phase 1d; ruling C17)."""
import os
import re
import sys

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import ci_areas                                          # noqa: E402

ALL = ["core", "agents", "view", "whole"]


def test_a_core_change_runs_every_suite():
    assert ci_areas.suites_for(["c1600/systems/market.py"]) == ALL
    assert ci_areas.suites_for(["c1600/orders/agent_actions.py", "docs/project/DECISIONS.md"]) == ALL
    assert ci_areas.suites_for(["tests/core/test_abasto.py"]) == ALL
    assert ci_areas.suites_for(["tests/golden/rule_city.json"]) == ALL


def test_an_agents_or_a_view_change_runs_its_suite_and_whole():
    assert ci_areas.suites_for(["c1600/brain/cerebro_cartagena.py", "studio/ontology.json"]) == ["agents", "whole"]
    assert ci_areas.suites_for(["tools/bake_off.py", "tests/agents/test_bake_off.py"]) == ["agents", "whole"]
    assert ci_areas.suites_for(["static/vista3d/main.js", "docs/view/FX_PLAN.md"]) == ["view", "whole"]
    assert ci_areas.suites_for(["c1600/server/spectate.py", "studio/world.json"]) == ["view", "whole"]
    assert ci_areas.suites_for(["c1600/brain/house_memory.py", "c1600/map/city_map.py"]) == ["agents", "view", "whole"]


def test_documents_alone_run_the_two_tests_that_read_the_layout_and_no_lint():
    docs = ["docs/core/ECONOMY_JOURNAL.md", "CLAUDE.md", "crew/a_note.txt", ".claude/agents/c16-qa.md", "docs/shots/a/b.png"]
    assert ci_areas.suites_for(docs) == ["docs"]
    assert not ci_areas.needs_lint(docs)
    assert ci_areas.needs_lint(docs + ["static/spectate.html"])


def test_a_file_no_rule_names_runs_everything():
    for path in (".github/workflows/tests.yml", "requirements.txt", "pytest.ini", "tests/conftest.py", "c1600/__init__.py",
                 "tests/whole/test_ontology.py", "tests/test_left_flat.py", "tools/build_ontology.py", "play_server.py",
                 "a_new_folder/thing.py", "tools/README.md", "tests/README.md"):
        assert ci_areas.suites_for([path]) == ALL, path


def test_the_ontology_file_alone_runs_no_suite_and_the_check_that_holds_it():
    assert ci_areas.suites_for(["studio/ontology.json"]) == []
    assert ci_areas.needs_lint(["studio/ontology.json"])
    assert ci_areas.suites_for([]) == [] and not ci_areas.needs_lint([])


def test_the_four_suites_together_are_the_whole_folder():
    """Every test file is under a suite's path; whole takes what is in no area's folder, a flat file included."""
    for folder in ("core", "agents", "view"):
        assert ci_areas.SUITES[folder] == "tests/" + folder and os.path.isdir(os.path.join(ROOT, "tests", folder))
    assert sorted(re.findall(r"--ignore=(\S+)", ci_areas.SUITES["whole"])) == ["tests/agents", "tests/core", "tests/view"]
    assert ci_areas.SUITES["whole"].split()[0] == "tests"
    for path in ci_areas.SUITES["docs"].split():
        assert os.path.isfile(os.path.join(ROOT, path)), path


def test_a_push_runs_everything_and_the_plan_names_each_suites_paths():
    p = ci_areas.plan([], everything=True)
    assert [s["suite"] for s in p["suites"]] == ALL and p["lint"] is True
    p = ci_areas.plan(["static/music.js"])
    assert p["suites"] == [{"suite": "view", "paths": "tests/view"}, {"suite": "whole", "paths": ci_areas.SUITES["whole"]}]


def test_every_area_folder_of_the_game_is_named_by_a_rule():
    """A new package under c1600/ must be given an area here, or its changes run everything without anyone choosing so."""
    for name in sorted(os.listdir(os.path.join(ROOT, "c1600"))):
        if os.path.isdir(os.path.join(ROOT, "c1600", name)) and not name.startswith("__"):
            assert ci_areas.area_of("c1600/%s/x.py" % name) in ("core", "agents", "view"), name


def test_the_workflow_runs_what_this_tool_says():
    yml = open(os.path.join(ROOT, ".github", "workflows", "tests.yml"), encoding="utf-8").read()
    assert "tools/ci_areas.py" in yml and "matrix.paths" in yml and "fromJson(needs.areas.outputs.suites)" in yml
    assert re.search(r"^  pytest:\s*$", yml, re.M), "main requires the check named pytest: the last job keeps the name"
