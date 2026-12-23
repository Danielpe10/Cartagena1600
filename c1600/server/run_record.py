# -*- coding: utf-8 -*-
"""
c1600/server/run_record.py -- everything a played or watched run leaves behind, in one folder
================================================================================
play_server.py makes one RunRecorder per run.  The folder is logs/runs/<date>_<time>_s<seed>_<start>/:

    run.json          how the run was started (arguments, seed, start, map, brain, branch and commit, code
                      version) and, once it ends, when and why, the turns played and any export that failed
    turns.jsonl       every turn's full log, one JSON object a line, written as the turn ends (a crash loses
                      nothing already played)
    map.jsonl         with the 1586 layer: the year, houses by stage and the wall's stretches, a line a turn
    view.jsonl.gz     what the spectator view was told each turn it asked for, written by replay.ViewWriter:
                      `python play_server.py --replay <folder>` plays it again with no simulation
    world_latest.sav  the whole world every config.RECORD_SAVE_EVERY turns (SimEngine.load reads it; run on from it)
    books.sqlite      the books of the play, written after every turn and at every order the gates decide: every
                      house's figures, the market, trades, letters, the council, events (c1600/brain/books.py; the
                      store the agent loop's tools read, docs/agents/AGENT_LOOP_DESIGN.md §4)
    looks.jsonl       with CEREBRO_LOOP=tools: each decision a house took through the agent loop, a line each: its
                      agenda, every tool call, the fix, the first and last decisions, the tokens

and when the run ends (the server stopped with Ctrl+C, or --turns reached), and also at every checkpoint (the game
page's "Guardar log" button, /end_run: the files below are written as they stand and the record goes on):

    world_final.sav   the world at the end
    run.txt           the readable run log (SimEngine.export_txt)
    thoughts.json     every line the brain gave (voices, plans, moods)
    brain_journal.txt the brain's prompts and answers of this run (the slice of logs/cerebro_journal.txt)
    decisions.jsonl   the agents' orders and what became of them (the slice of logs/decisions.jsonl)
    summary.md        the headline: years, people, treasury, wall, rebuilding, and every house of the simulation
                      (the player's own house is not among them: it is not in the turn log's agents)

Each step of the ending is tried on its own: one failing export does not stop the others; failures are listed
in run.json.  finish() runs once, whatever calls it first; checkpoint() may run any number of times before it.
The brain journal and the decisions log are shared files that the brain sets aside when they grow too large
(cerebro.rotate_journal): the run's part is taken from the file live at the start, from its offset then, plus
every file set aside since and the live one.  The folder name carries the second the run began; a second run
started in the same second gets _2, _3...  Closing the console window kills the process without
running exit handlers on Windows: stop the server with Ctrl+C.  Even then turns.jsonl and world_latest.sav hold
the run up to the last turn (or the last save).
"""
from __future__ import annotations

import datetime
import json
import os
import subprocess
import threading
from typing import Any, Callable, Dict, List, Optional

from c1600 import ROOT as _ROOT


def _git(*args: str) -> str:
    try:
        return subprocess.run(["git", *args], cwd=_ROOT, capture_output=True, text=True, timeout=10).stdout.strip()
    except Exception:
        return ""


def _head_from_files(root: str = None) -> tuple:
    """(branch, short commit) read from the repository's files, for where there is no git (the Docker image): the
    worktree's .git names its gitdir by a Windows path; compose.yaml mounts the main repository's .git read-only at
    /repo.git (CARTAGENA_GITDIR_MOUNT), so the same tail is looked for there.  Reads only; ("", "") when not found."""
    root = root or _ROOT
    try:
        dot = os.path.join(root, ".git")
        if os.path.isdir(dot):
            gitdir = dot
        else:
            with open(dot, encoding="utf-8") as f:
                gitdir = f.read().split("gitdir:", 1)[1].strip()
            if not os.path.isdir(gitdir):
                tail = gitdir.replace("\\", "/").split("/.git/", 1)[1] if "/.git/" in gitdir.replace("\\", "/") else ""
                gitdir = os.path.join(os.environ.get("CARTAGENA_GITDIR_MOUNT", "/repo.git"), tail)
        common = gitdir
        if os.path.exists(os.path.join(gitdir, "commondir")):
            with open(os.path.join(gitdir, "commondir"), encoding="utf-8") as f:
                common = os.path.normpath(os.path.join(gitdir, f.read().strip()))
        with open(os.path.join(gitdir, "HEAD"), encoding="utf-8") as f:
            head = f.read().strip()
        if not head.startswith("ref:"):
            return "", head[:7]
        ref = head[4:].strip()
        branch = ref[len("refs/heads/"):] if ref.startswith("refs/heads/") else ref
        for base in (gitdir, common):
            p = os.path.join(base, *ref.split("/"))
            if os.path.exists(p):
                with open(p, encoding="utf-8") as f:
                    return branch, f.read().strip()[:7]
        with open(os.path.join(common, "packed-refs"), encoding="utf-8") as f:
            for line in f:
                if line.strip().endswith(" " + ref):
                    return branch, line.split()[0][:7]
        return branch, ""
    except Exception:
        return "", ""


_HEAD = 256                     # bytes that identify a shared log file (its first ones) across a rotation


def _head(path: str) -> bytes:
    try:
        with open(path, "rb") as f:
            return f.read(_HEAD)
    except OSError:
        return b""


def _size(path: str) -> int:
    try:
        return os.path.getsize(path)
    except OSError:
        return 0


class RunRecorder:
    def __init__(self, sim: Any, meta: Dict[str, Any], thoughts: Optional[Callable[[], List[dict]]] = None,
                 brain_status: Optional[Callable[[], dict]] = None, root: Optional[str] = None,
                 brain_report: Optional[Callable[[], dict]] = None,
                 brain_memory: Optional[Callable[[], dict]] = None):
        self.sim = sim
        self.thoughts = thoughts
        self.brain_status = brain_status
        self.brain_memory = brain_memory          # Cerebro.memory_state: what every house remembers (review F6)
        self.brain_report = brain_report          # Cerebro.run_report: the run's model cost (QA 2026-12-05, finding 6)
        self._lock = threading.Lock()
        self._done = False
        self._started = datetime.datetime.now()
        stamp = self._started.strftime("%Y%m%d_%H%M%S")
        name = "{}_s{}_{}".format(stamp, getattr(sim, "seed", ""), meta.get("start", ""))
        base = os.path.join(root or os.path.join(_ROOT, "logs", "runs"), name)
        os.makedirs(os.path.dirname(base), exist_ok=True)
        self.folder, k = base, 1
        while True:                                              # never share a folder with another run
            try:
                os.makedirs(self.folder)
                break
            except FileExistsError:
                k += 1
                self.folder = "{}_{}".format(base, k)
        from c1600.orders import agent_actions
        from c1600.brain import cerebro_cartagena as cerebro
        self._slices = {"brain_journal.txt": (cerebro.JOURNAL_FILE, _size(cerebro.JOURNAL_FILE), _head(cerebro.JOURNAL_FILE)),
                        "decisions.jsonl": (agent_actions.DECISIONS_FILE, _size(agent_actions.DECISIONS_FILE),
                                            _head(agent_actions.DECISIONS_FILE))}
        try:
            from c1600.sim import worldstate
            code = worldstate.code_version()
        except Exception:
            code = ""
        commit = _git("rev-parse", "--short", "HEAD")
        have_git = bool(commit)
        branch = _git("branch", "--show-current") if have_git else ""
        if not have_git:                                       # no git here (Docker): read the repository's files
            branch, commit = _head_from_files()
        self.meta = dict(meta)
        self.meta.update({"folder": self.folder, "started": datetime.datetime.now().isoformat(timespec="seconds"),
                          "branch": branch, "commit": commit,
                          "uncommitted": bool(_git("status", "--porcelain", "--untracked-files=no")) if have_git else None,
                          "code_version": code, "seed": getattr(sim, "seed", None),
                          "turn_at_start": int(getattr(sim, "turn", 0) or 0), "errors": [], "checkpoints": []})
        self._write_meta()
        self.books = None                 # the play's books: a store that cannot open leaves the record as it was
        try:
            from c1600.brain import books as _books
            self.books = _books.Books(os.path.join(self.folder, "books.sqlite"), getattr(sim, "seed", None),
                                      getattr(sim, "scenario", None)).attach(sim)
        except Exception as e:
            self.meta["errors"].append("books.sqlite: {}: {}".format(type(e).__name__, e))
        print("  Registro de la partida: {}".format(self.folder))

    # -- during the run ----------------------------------------------------------------------------------------
    def _write_meta(self) -> None:
        with open(os.path.join(self.folder, "run.json"), "w", encoding="utf-8") as f:
            json.dump(self.meta, f, indent=2, ensure_ascii=False, default=str)

    def turn(self, tl: dict, map_state: Optional[dict] = None) -> None:
        """After every turn: the turn's log, the map line, and the world every RECORD_SAVE_EVERY turns."""
        with self._lock:
            if self._done:
                return
            with open(os.path.join(self.folder, "turns.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(tl, ensure_ascii=False, default=str) + "\n")
            if getattr(self, "books", None) is not None:
                self.books.write_turn(tl, getattr(getattr(self.sim, "market", None), "last_price", None))
            if map_state:
                line = dict(map_state, turn=tl.get("turn"))
                with open(os.path.join(self.folder, "map.jsonl"), "a", encoding="utf-8") as f:
                    f.write(json.dumps(line, ensure_ascii=False, default=str) + "\n")
            from c1600.sim import config
            t = int(tl.get("turn") or 0)
            every = int(getattr(config, "RECORD_SAVE_EVERY", 10) or 0)
            if t and every and t % every == 0:
                self._try("world_latest.sav", lambda p: self.sim.save(p))
                if getattr(self, "books", None) is not None:
                    self.books.mark(t, "world_latest.sav")   # a world loaded from it gets these books back (open_for)
                self._try("memory.json", self._memory)

    def looks(self, row: dict) -> None:
        """One decision of the agent loop (Cerebro.on_looks), from the brain's thread, as it is taken. Its own file
        and no lock: a slow ending must not hold the brain, and a line lost is noted once."""
        try:
            with open(os.path.join(self.folder, "looks.jsonl"), "a", encoding="utf-8") as f:
                f.write(json.dumps(row, ensure_ascii=False, default=str) + "\n")
        except Exception as e:
            if not any(x.startswith("looks.jsonl") for x in self.meta["errors"]):
                self.meta["errors"].append("looks.jsonl: {}: {}".format(type(e).__name__, e))

    # -- at the end --------------------------------------------------------------------------------------------
    def _try(self, name: str, fn: Callable[[str], Any]) -> None:
        path = os.path.join(self.folder, name)
        try:
            fn(path)
        except Exception as e:                                   # one failing export never stops the others
            self.meta["errors"].append("{}: {}: {}".format(name, type(e).__name__, e))

    def _slice(self, path: str, src: str, offset: int, head: bytes) -> None:
        """The run's part of a shared log: from `offset` in the file that was live at the start (found by its first
        bytes, live or set aside since), then every file set aside after the start, then the live file."""
        stem, ext = os.path.splitext(src)
        folder, prefix = os.path.dirname(src), os.path.basename(stem) + "_"
        since = self._started.timestamp() - 1.0
        aside = []
        try:
            aside = sorted((os.path.join(folder, f) for f in os.listdir(folder) if f.startswith(prefix) and f.endswith(ext)
                            and os.path.getmtime(os.path.join(folder, f)) >= since), key=os.path.getmtime)
        except OSError:
            pass
        parts = aside + ([src] if os.path.exists(src) else [])
        with open(path, "wb") as out:
            for f in parts:
                same = bool(head) and _head(f)[:len(head)] == head and _size(f) >= offset
                with open(f, "rb") as fh:
                    fh.seek(offset if same else 0)
                    out.write(fh.read())

    def finish(self, reason: str) -> str:
        """Write everything the run leaves behind and close the record.  Once; later calls return the folder."""
        with self._lock:
            if self._done:
                return self.folder
            self._done = True
        return self._write_all(reason, final=True)

    def checkpoint(self, reason: str) -> str:
        """Write everything the run leaves behind as it stands now; the record goes on (the game page's
        "Guardar log").  After finish() it does nothing."""
        with self._lock:
            if self._done:
                return self.folder
            self.meta["checkpoints"].append({"at": datetime.datetime.now().isoformat(timespec="seconds"),
                                             "turn": int(getattr(self.sim, "turn", 0) or 0), "reason": reason})
            return self._write_all(reason, final=False)

    def _write_all(self, reason: str, final: bool) -> str:
        """Quickest and most needed first, slowest last: a window closed during the ending (2026-12-04, turn 190:
        cut off in run.txt) still leaves the reason, the summary, the world, the thoughts and the slices."""
        sim = self.sim
        print("  Guardando la partida ... no cierres la ventana hasta 'Partida guardada'.")
        self.meta.update({"turns": len(getattr(sim, "log", None) or []), "last_turn": int(getattr(sim, "turn", 0) or 0)})
        self.meta.pop("files", None)      # back only when every file is written: an ending cut off after a "Guardar log"
        if final:                         # checkpoint no longer looks finished (QA 2026-12-04, N2)
            self.meta.setdefault("ended", datetime.datetime.now().isoformat(timespec="seconds"))  # finish_run keeps it
            self.meta["reason"] = reason
        if self.brain_status:
            try:
                self.meta["brain"] = self.brain_status()
            except Exception:
                pass
        self._write_meta()
        self._try("summary.md", self._summary)
        if getattr(self, "brain_report", None):
            self._try("run_report.md", self._run_report)
        self._try("world_final.sav", lambda p: sim.save(p))
        if getattr(self, "books", None) is not None:
            self.books.mark(int(getattr(sim, "turn", 0) or 0), "world_final.sav")
        self._try("memory.json", self._memory)
        if final and getattr(self, "books", None) is not None:
            if self.books.failed:
                self.meta["errors"].append("books.sqlite: {} writes failed".format(self.books.failed))
            self.books.close()
            self.books = None
        if self.thoughts:
            self._try("thoughts.json", self._thoughts)
        for name, (src, offset, head) in self._slices.items():
            self._try(name, lambda p, s=src, o=offset, h=head: self._slice(p, s, o, h))
        self._write_meta()
        self._try("run.txt", lambda p: sim.export_txt(p))          # the slow one: minutes on a long run
        self.meta["files"] = sorted(os.listdir(self.folder))
        self._write_meta()
        print("  Partida guardada ({}): {}".format(reason if final else "punto de control, la partida sigue", self.folder))
        return self.folder

    def _memory(self, path: str) -> None:
        """What each cast house remembers, beside the world file (the brain is not in the save)."""
        if not self.brain_memory:
            return
        tmp = path + ".tmp"
        with open(tmp, "w", encoding="utf-8") as f:
            state = dict(self.brain_memory() or {}, seed=getattr(self.sim, "seed", None),
                         scenario=self.meta.get("scenario") or getattr(self.sim, "scenario", None),
                         world_turn=int(getattr(self.sim, "turn", 0) or 0))
            json.dump(state, f, ensure_ascii=False, indent=1, default=str)
        os.replace(tmp, path)

    def _run_report(self, path: str) -> None:
        """The model's cost and calls for this run, as tables (cerebro_cartagena.format_run_report)."""
        report = self.brain_report()
        self.meta["cost"] = {k: report.get(k) for k in ("provider", "model", "turns", "calls", "errors", "cost_usd",
                                                         "decisions", "cost_per_decision_usd", "cost_per_100_turns_usd")}
        with open(path, "w", encoding="utf-8") as f:
            from c1600.brain import cerebro_cartagena
            f.write(cerebro_cartagena.format_run_report(report))

    def _thoughts(self, path: str) -> None:
        with open(path, "w", encoding="utf-8") as f:
            json.dump(self.thoughts(), f, indent=1, ensure_ascii=False, default=str)

    def _summary(self, path: str) -> None:
        sim = self.sim
        log = getattr(sim, "log", None) or []
        tl = log[-1] if log else {}
        town, gov = tl.get("town") or {}, tl.get("governor") or {}
        agents = tl.get("agents") or []
        lines = ["# Run {}".format(os.path.basename(self.folder)), "",
                 "- Started: {} · start {} · scenario {} · map {} · seed {} · brain {}".format(
                     self.meta.get("started"), self.meta.get("start"),
                     self.meta.get("scenario") or getattr(self.sim, "scenario", ""), self.meta.get("map"),
                     self.meta.get("seed"), self.meta.get("provider")),
                 "- Code: branch `{}` at `{}`{}".format(self.meta.get("branch"), self.meta.get("commit"),
                                                       " (with uncommitted changes)" if self.meta.get("uncommitted") else ""),
                 "- Turns played: {} (last turn {})".format(len(log), tl.get("turn", 0))]
        first = log[0] if log else {}
        try:
            from c1600.map import ashes_view
            if self.meta.get("start") == "1586":
                lines.append("- Years: {} to {}".format(ashes_view.year_of(first.get("turn", 0)), ashes_view.year_of(tl.get("turn", 0))))
        except Exception:
            pass
        lines += ["", "## The city", "",
                  "| | first turn | last turn |", "|---|---|---|",
                  "| Population | {} | {} |".format((first.get("town") or {}).get("population", ""), town.get("population", "")),
                  "| Contentment | {} | {} |".format((first.get("town") or {}).get("happiness", ""), town.get("happiness", "")),
                  "| Treasury (pesos) | {} | {} |".format(round(float((first.get("governor") or {}).get("treasury") or 0)),
                                                         round(float(gov.get("treasury") or 0))),
                  "| Buildings sound (share) | {} | {} |".format((first.get("city") or {}).get("rebuilt_share", ""),
                                                               (tl.get("city") or {}).get("rebuilt_share", ""))]
        m = tl.get("muralla") or {}
        if m:
            lines.append("| Wall stretches built | | {} of {} ({} por remate, {} por administración; {} contracts failed) |".format(
                m.get("built", 0), m.get("total", 0), m.get("by_remate", 0), m.get("by_administracion", 0), m.get("failed", 0)))
        live = [a for a in agents if not a.get("bankrupt")]
        lines += ["", "## The houses", "", "{} houses, {} bankrupt.".format(len(agents), len(agents) - len(live)), "",
                  "| House | Type | Archetype | Gold | Cash flow | Bankrupt |", "|---|---|---|---|---|---|"]
        for a in sorted(agents, key=lambda a: -float(a.get("gold") or 0)):
            lines.append("| {} | {} | {} | {} | {} | {} |".format(
                a.get("name"), a.get("agent_type", ""), a.get("archetype", ""), round(float(a.get("gold") or 0)),
                round(float(a.get("true_cash_flow") or 0)), "yes" if a.get("bankrupt") else ""))
        if self.meta["errors"]:
            lines += ["", "## Exports that failed", ""] + ["- " + e for e in self.meta["errors"]]
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
