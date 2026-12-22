# -*- coding: utf-8 -*-
"""tools/test_fast.py -- the test suite on Python 3.12, across several processors, in a throwaway container.

Why: the suite uses one processor, and on a slow machine the quick suite takes 14 to 23 minutes in the game's
Docker image with the worktree bind-mounted.  Measured 2026-12-15 on the laptop: the same suite, copied into the
container and run across 6 processes, took 5 to 6 minutes and passed the same tests.

It runs the tests only.  The gate is also `ruff check .` and `python tools/build_ontology.py --check`, and the
slow tests, which this runs only with --all.

    python tools/test_fast.py                       # the quick suite (not slow), this worktree as it is on disk
    python tools/test_fast.py --all                 # the slow tests too: what GitHub's check runs
    python tools/test_fast.py tests/core/test_cabildo.py -k vote
    python tools/test_fast.py --workers 4
    python tools/test_fast.py tests/core/test_licences.py -m slow     # your own -m replaces "not slow"

What it does: packs the files git knows of in this worktree (tracked, and untracked ones that are not ignored;
so work not yet committed is tested, and logs/ and scriptoutputs/ are left out), streams them into a new
container of the image `cartagena-game:latest` (docs/project/DOCKER.md), unpacks them on the container's own disk and
runs pytest there with pytest-xdist.  The container is removed at the end.  Nothing is written on this machine,
in the worktree or outside it, so two of these can run at once, on one worktree or several.

It needs Docker running and the image built.  The launching Python may be any version from 3.8: it only packs
files and starts Docker.  If the image has no pytest-xdist (it is in requirements.txt since 2026-12-15; images
built before are without it), the container fetches it for this one run, which needs the network.

The tests of one file stay in one process, in their order (`--dist loadfile`): several files keep a folder of
their own for all their tests (tests/view/test_seat.py), and two processes in it read each other's saves.
A test that fails here and passes alone has met another test's leftovers: say so, do not rerun until it passes.
`--workers 1` runs the suite in one process, in the same container, to tell the two apart.

Exit code: pytest's own.  2: Docker was not found, or a file could not be packed (no test is run on part of a
tree).  90: the container could not unpack the tree or fetch the plug-in, and no test ran.  130: stopped.
"""
from __future__ import annotations

import argparse, os, subprocess, sys, tarfile, time, uuid
from typing import List, Optional

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMAGE = "cartagena-game:latest"
XDIST = "pytest-xdist==3.9.0"            # the pin in requirements.txt; fetched only when the image lacks it
ENDED_WITHIN = 5                         # seconds given to Docker to end, before a failed pack is called our own fault
SETUP_FAILED = 90                        # the container could not unpack or fetch the plug-in: no test ran
WORK = "/tmp/src"                        # on the container's own disk: a bind mount is slower and can be written to


def files_to_pack(root: str = ROOT) -> List[str]:
    """The files git knows of in this worktree, as they are on disk: tracked, plus untracked and not ignored."""
    out = subprocess.run(["git", "-C", root, "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
                         check=True, stdout=subprocess.PIPE).stdout
    names = [n for n in out.decode("utf-8").split("\0") if n]
    return [n for n in names if os.path.isfile(os.path.join(root, n))]      # a tracked file deleted on disk is left out


def pack(root: str, names: List[str], out) -> None:
    """Write the files as one tar stream to `out` (a path, or a file object such as the container's input)."""
    opened = tarfile.open(out, "w") if isinstance(out, str) else tarfile.open(fileobj=out, mode="w|")
    with opened as tar:
        for n in names:
            tar.add(os.path.join(root, n), arcname=n, recursive=False)


def workers_default() -> int:
    """Leave two processors for the machine; never fewer than 2 processes, never more than 6."""
    return max(2, min(6, (os.cpu_count() or 4) - 2))


def container_script(pytest_args: List[str], workers: int, slow: bool) -> str:
    """The shell line the container runs.  Arguments are passed as "$@", so none of them is read by the shell."""
    marker = "" if slow else " -m 'not slow'"            # before "$@": pytest keeps the last -m, so the caller's wins
    spread = " -n {} --dist loadfile".format(workers) if workers > 1 else ""
    fetch = (" && (python -c 'import xdist' 2>/dev/null || pip install -q --user --disable-pip-version-check {})"
             .format(XDIST)) if workers > 1 else ""
    return ("{{ mkdir -p {w} && tar -x -C {w} && cd {w}{fetch}; }} || "
            "{{ echo 'test_fast: the tree could not be set up in the container; no test ran' >&2; exit {bad}; }}; "
            "exec python -m pytest -q -p no:cacheprovider{marker}{spread} \"$@\"").format(
                w=WORK, fetch=fetch, marker=marker, spread=spread, bad=SETUP_FAILED)


def docker_command(name: str, image: str, script: str, pytest_args: List[str]) -> List[str]:
    return ["docker", "run", "--rm", "-i", "--name", name, "-e", "PYTHONUTF8=1", "-e", "PYTHONDONTWRITEBYTECODE=1",
            "--entrypoint", "sh", image, "-c", script, "sh"] + list(pytest_args)


def with_paths(pytest_args: List[str], root: str = ROOT) -> List[str]:
    """Paths as the container reads them (a\\b typed on Windows becomes a/b); `tests` when no file or folder is named."""
    out, named = [], False
    for a in pytest_args:
        if not a.startswith("-"):
            path, sep, rest = a.partition("::")
            path = path.replace("\\", "/")
            if os.path.exists(os.path.join(root, path)):
                a, named = path + sep + rest, True
        out.append(a)
    return out if named else ["tests"] + out


def remove(name: str, env: dict) -> None:
    subprocess.run(["docker", "rm", "-f", name], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, env=env)


def main(argv: Optional[List[str]] = None) -> int:
    ap = argparse.ArgumentParser(description="Run the tests across several processors in a throwaway container.")
    ap.add_argument("--workers", type=int, default=workers_default(), help="processes (default: processors less two, 2 to 6)")
    ap.add_argument("--all", action="store_true", help="the slow tests too (GitHub's check runs them)")
    ap.add_argument("--image", default=IMAGE)
    args, pytest_args = ap.parse_known_args(argv)
    pytest_args = with_paths(pytest_args)
    names = files_to_pack(ROOT)
    name = "c1600-tests-{}".format(uuid.uuid4().hex[:8])
    env = dict(os.environ, MSYS_NO_PATHCONV="1")          # Git Bash must not rewrite the paths in the command
    t0 = time.time()
    print("{} files; container {}; {} process(es); {}".format(
        len(names), name, args.workers, "every test" if args.all else "the quick suite"), flush=True)
    try:
        # The pack goes straight into the container: no file is written on this machine, inside the tree or out of it.
        proc = subprocess.Popen(docker_command(name, args.image, container_script(pytest_args, args.workers, args.all),
                                               pytest_args), stdin=subprocess.PIPE, env=env)
        try:
            pack(ROOT, names, proc.stdin)
        except Exception as e:
            try:                                          # a pipe that broke because Docker gave up (no such image)
                early = proc.wait(timeout=ENDED_WITHIN)   # shows here a moment before Docker's own exit does
            except subprocess.TimeoutExpired:
                early = None
            if early is None:                             # the container still waits for the tree: the fault is here.
                remove(name, env)                         # It must not go on with the part it was sent.
                proc.wait()
                print("Could not pack the tree ({}: {}). No test was run.".format(type(e).__name__, e))
                return 2
            # else the container ended first and closed the pipe; its own output and exit code say why
        finally:
            try:
                proc.stdin.close()
            except OSError:
                pass
        code = proc.wait()
    except FileNotFoundError:
        print("Docker was not found. Start Docker Desktop, or run the tests with your own Python 3.12.")
        return 2
    except KeyboardInterrupt:
        remove(name, env)
        print("Stopped; container {} removed.".format(name))
        return 130
    print("Finished in {:.0f} s, exit code {}{}.".format(
        time.time() - t0, code, " (set-up failed in the container; no test ran)" if code == SETUP_FAILED else ""))
    return code


if __name__ == "__main__":
    sys.exit(main())
