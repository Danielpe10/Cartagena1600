"""Finish a run record whose ending was cut off (window closed, process killed), from its world_final.sav.

    python tools/finish_run.py logs/runs/<run folder>

Writes only the files that are missing (run.txt, report.html, summary.md) into the run's own folder, gives run.json
its reason, and keeps everything already there as it is (the save first of all).  A run whose record was finished
(run.json lists its files and has a reason) is refused.  What cannot be recovered (the brain's thoughts and the
journal/decisions slices were in the stopped server's memory) is named in run.json's "errors", and only if missing.
First used 2026-12-04 on a 190-turn run."""
import datetime, json, os, sys, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, "cerebro")]


def finish(folder: str) -> str:
    from c1600.server import run_record
    from c1600.sim.engine import SimEngine
    d = os.path.abspath(folder)
    with open(os.path.join(d, "run.json"), encoding="utf-8") as f:
        meta = json.load(f)
    if meta.get("reason") and meta.get("files"):
        raise SystemExit("already finished ({}): nothing to do".format(meta["reason"]))
    have = set(os.listdir(d))
    sim = SimEngine.load(os.path.join(d, "world_final.sav"))
    rec = run_record.RunRecorder.__new__(run_record.RunRecorder)
    rec.sim, rec.folder, rec.thoughts, rec.brain_status = sim, d, None, None
    rec._lock, rec._done, rec._slices = threading.Lock(), False, {}
    rec.meta = meta
    rec.meta.setdefault("errors", [])
    rec.meta.setdefault("checkpoints", [])
    rec._started = datetime.datetime.fromisoformat(rec.meta["started"])
    rec._try = lambda name, fn, _t=rec._try: None if name in have else _t(name, fn)   # write only what is missing
    lost = [n for n in ("thoughts.json", "brain_journal.txt", "decisions.jsonl") if n not in have]
    rec.meta["errors"].append("ending cut off; finished from world_final.sav on {}{}".format(
        datetime.datetime.now().isoformat(timespec="seconds"),
        " (not recoverable: {})".format(", ".join(lost)) if lost else ""))
    return rec._write_all(meta.get("reason") or "server stopped (ending finished afterwards from world_final.sav)",
                          final=True)


if __name__ == "__main__":
    if len(sys.argv) != 2:
        raise SystemExit(__doc__)
    print(finish(sys.argv[1]))
