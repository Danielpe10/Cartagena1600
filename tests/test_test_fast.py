"""tools/test_fast.py: the suite across several processors in a throwaway container. Docker itself is not run here."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import test_fast                                         # noqa: E402


def test_the_container_runs_on_its_own_disk_and_leaves_the_slow_tests_out_unless_asked():
    quick = test_fast.container_script(["tests"], 6, slow=False)
    assert "tar -x -C /tmp/src" in quick and "cd /tmp/src" in quick
    assert "-m 'not slow'" in quick and " -n 6" in quick and "-p no:cacheprovider" in quick
    assert "not slow" not in test_fast.container_script(["tests"], 6, slow=True)


def test_one_process_asks_for_no_plug_in():
    alone = test_fast.container_script(["tests"], 1, slow=False)
    assert " -n " not in alone and "xdist" not in alone
    assert "import xdist" in test_fast.container_script(["tests"], 2, slow=False), "the plug-in is fetched only when the image lacks it"


def test_what_the_caller_types_reaches_pytest_as_arguments_and_never_as_shell():
    odd = ["tests/test_sim.py", "-k", "a; rm -rf /"]
    cmd = test_fast.docker_command("c1600-tests-x", "img", test_fast.container_script(odd, 2, False), odd)
    assert cmd[-3:] == odd and "rm -rf" not in cmd[cmd.index("-c") + 1]
    assert "--rm" in cmd and "-v" not in cmd, "removed at the end, and no folder of the machine is mounted"


def test_the_pin_fetched_is_the_one_in_the_requirements():
    with open(os.path.join(ROOT, "requirements.txt"), encoding="utf-8") as f:
        assert test_fast.XDIST in f.read().split()


def test_the_pack_is_what_git_knows_of_as_it_is_on_disk(tmp_path):
    import shutil, subprocess, tarfile
    if shutil.which("git") is None:                   # the game's image has no git: GitHub's check and a laptop do
        pytest.skip("git is not installed here")
    if os.path.exists(os.path.join(ROOT, ".git")):    # not so inside test_fast's own container, which holds a copy
        names = test_fast.files_to_pack(ROOT)
        assert "tools/test_fast.py" in names and "requirements.txt" in names
        assert not any(n.startswith("logs/") or "__pycache__" in n for n in names)
    repo = tmp_path / "r"
    repo.mkdir()
    run = lambda *a: subprocess.run(["git", "-C", str(repo)] + list(a), check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    run("init", "-q")
    (repo / ".gitignore").write_text("ignored.txt\n", encoding="utf-8")
    (repo / "kept.txt").write_text("committed", encoding="utf-8")
    (repo / "gone.txt").write_text("x", encoding="utf-8")
    run("add", "-A")
    (repo / "kept.txt").write_text("changed on disk", encoding="utf-8")       # not committed: still what is tested
    (repo / "new.txt").write_text("untracked", encoding="utf-8")
    (repo / "ignored.txt").write_text("no", encoding="utf-8")
    (repo / "gone.txt").unlink()
    names = test_fast.files_to_pack(str(repo))
    assert sorted(names) == [".gitignore", "kept.txt", "new.txt"]
    test_fast.pack(str(repo), names, str(tmp_path / "s.tar"))
    with tarfile.open(str(tmp_path / "s.tar")) as tar:
        assert tar.extractfile("kept.txt").read() == b"changed on disk"
