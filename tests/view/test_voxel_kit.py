"""The 3D view's building kit can be built as written (tools/voxel/voxel.py check; docs/view/VISTA_3D_PLAN.md, gate 2)."""
import importlib.util
import os

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


def _voxel():
    spec = importlib.util.spec_from_file_location("voxel_gate", os.path.join(ROOT, "tools", "voxel", "voxel.py"))
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def test_the_kit_in_the_repository_passes_its_gate():
    fails, _notes = _voxel().check()
    assert fails == []


def test_the_gate_catches_a_house_that_names_what_the_kit_lacks():
    v = _voxel()
    vox = v._load("studio/voxels.json")
    vox["kit"]["houses"][0]["walls"] = "no_such_palette"
    vox["kit"]["houses"][0]["door"] = "no_such_door"
    vox["kit"]["wood"]["door"] = "#12345"
    fails, _notes = v.check(vox=vox)
    assert any("no_such_palette" in f for f in fails)
    assert any("no_such_door" in f for f in fails)
    assert any("#12345" in f for f in fails)
