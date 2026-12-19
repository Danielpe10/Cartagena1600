"""tools/test_fast.py: the suite across several processors in a throwaway container. Docker itself is not run here."""
import os
import sys

import pytest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path[:0] = [ROOT, os.path.join(ROOT, "tools")]

import test_fast                                         # noqa: E402


def test_the_container_runs_on_its_own_disk_and_leaves_the_slow_tests_out_unless_asked():
    quick = test_fast.container_script(["tests"], 6, slow=False)
    assert "tar -x -C /tmp/src" in quick and "cd /tmp/src" in quick
    assert "-m 'not slow'" in quick and " -n 6 --dist loadfile" in quick and "-p no:cacheprovider" in quick
    assert quick.index("-m 'not slow'") < quick.index('"$@"'), "pytest keeps the last -m: the caller's own must come after"
    assert "exit {}".format(test_fast.SETUP_FAILED) in quick, "a failed unpack is not taken for a test result"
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


def test_a_path_typed_the_windows_way_is_read_and_no_path_means_the_suite(tmp_path):
    (tmp_path / "tests").mkdir()
    (tmp_path / "tests" / "test_a.py").write_text("", encoding="utf-8")
    root = str(tmp_path)
    assert test_fast.with_paths(["tests\\test_a.py::test_x", "-k", "vote"], root) == ["tests/test_a.py::test_x", "-k", "vote"]
    assert test_fast.with_paths(["-k", "vote"], root) == ["tests", "-k", "vote"]          # -k's word is not a path
    assert test_fast.with_paths([], root) == ["tests"]


class _Container:
    """Stands in for `docker run`: takes the pack on its input and ends with a set exit code."""
    def __init__(self, code, ended=False):
        import io
        self.stdin, self.code, self.ended, self.cmd = io.BytesIO(), code, ended, None

    def wait(self, timeout=None):
        if timeout is not None and not self.ended:
            raise test_fast.subprocess.TimeoutExpired("docker", timeout)
        return self.code


def _run_main(monkeypatch, tmp_path, container, pack=None, args=()):
    (tmp_path / "a.txt").write_text("a", encoding="utf-8")
    removed = []
    monkeypatch.setattr(test_fast, "ROOT", str(tmp_path))
    monkeypatch.setattr(test_fast, "files_to_pack", lambda root: ["a.txt"])
    monkeypatch.setattr(test_fast, "remove", lambda name, env: removed.append(name))
    if pack:
        monkeypatch.setattr(test_fast, "pack", pack)

    def popen(cmd, **kw):
        container.cmd = cmd
        return container
    monkeypatch.setattr(test_fast.subprocess, "Popen", popen)
    return test_fast.main(list(args)), removed


def test_the_exit_code_is_pytests_and_the_whole_suite_is_the_default(monkeypatch, tmp_path):
    for code in (0, 1, 5):
        box = _Container(code)
        got, removed = _run_main(monkeypatch, tmp_path, box, args=["--workers", "3", "-k", "vote"])
        assert got == code and not removed
        assert box.cmd[-3:] == ["tests", "-k", "vote"] and " -n 3 " in box.cmd[box.cmd.index("-c") + 1]


def test_a_file_that_cannot_be_packed_ends_the_run_and_no_test_runs_on_part_of_the_tree(monkeypatch, tmp_path, capsys):
    def broken(root, names, out):
        out.write(b"half a tree")
        raise PermissionError("a.txt is locked")
    got, removed = _run_main(monkeypatch, tmp_path, _Container(0), pack=broken)
    assert got == 2 and len(removed) == 1 and removed[0].startswith("c1600-tests-")
    assert "No test was run" in capsys.readouterr().out


def test_a_container_that_ended_first_reports_its_own_exit_code(monkeypatch, tmp_path):
    def pipe_closed(root, names, out):
        raise BrokenPipeError()
    got, removed = _run_main(monkeypatch, tmp_path, _Container(125, ended=True), pack=pipe_closed)
    assert got == 125 and not removed


def test_stopping_removes_the_container(monkeypatch, tmp_path):
    def stopped(root, names, out):
        raise KeyboardInterrupt()
    box = _Container(0)
    got, removed = _run_main(monkeypatch, tmp_path, box, pack=stopped)
    assert got == 130 and len(removed) == 1


def _sh_and_tar():
    import shutil
    return os.name != "nt" and shutil.which("sh") and shutil.which("tar")


@pytest.mark.skipif(not _sh_and_tar(), reason="the container's shell line needs sh and tar")
def test_the_containers_shell_line_unpacks_runs_in_the_tree_and_passes_the_exit_code(tmp_path, monkeypatch):
    """The line is run, not read: a pytest started by it sits in the unpacked tree, and a bad pack is exit 90."""
    import subprocess, tarfile
    src, work = tmp_path / "src", tmp_path / "work"
    (src / "tests").mkdir(parents=True)
    (src / "tests" / "test_here.py").write_text(
        "import os\ndef test_here():\n    assert os.path.samefile(os.getcwd(), {!r})\n"
        "def test_asked_to_fail():\n    assert not os.environ.get('C1600_FAIL')\n".format(str(work)), encoding="utf-8")
    with tarfile.open(str(tmp_path / "s.tar"), "w") as tar:
        tar.add(str(src / "tests" / "test_here.py"), arcname="tests/test_here.py")
    monkeypatch.setattr(test_fast, "WORK", str(work))
    script = test_fast.container_script(["tests/test_here.py"], 1, slow=False)
    env = dict(os.environ, PATH=os.path.dirname(sys.executable) + os.pathsep + os.environ.get("PATH", ""))
    if not os.path.exists(os.path.join(os.path.dirname(sys.executable), "python")):
        pytest.skip("this interpreter is not named python")

    def run(stdin_path, **more):
        with open(stdin_path, "rb") as f:
            return subprocess.run(["sh", "-c", script, "sh", "tests/test_here.py"], stdin=f, env=dict(env, **more),
                                  stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    ok = run(str(tmp_path / "s.tar"))
    assert ok.returncode == 0, ok.stdout.decode("utf-8", "replace")
    assert run(str(tmp_path / "s.tar"), C1600_FAIL="1").returncode == 1
    (tmp_path / "bad.tar").write_bytes(b"this is not a tar file" * 100)
    bad = run(str(tmp_path / "bad.tar"))
    assert bad.returncode == test_fast.SETUP_FAILED and b"no test ran" in bad.stdout
