"""Finish a run record whose ending was cut off (window closed, process killed), from its world_final.sav.

    python tools/finish_run.py logs/runs/<run folder>

Writes only the files that are missing (run.txt, report.html, summary.md) into the run's own folder, gives run.json
its reason, and keeps everything already there as it is (the save first of all).  A run whose record was finished
(run.json lists its files and has a reason, and run.txt and report.html are
no older than the save) is refused.  What cannot be recovered (the brain's thoughts and the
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
    # run.txt and report.html are written after the save: older than it, after a "Guardar log" checkpoint, they are the
    # checkpoint's, not this ending's (QA 2026-12-04, N2), and count as missing.  Only where run.json lists a checkpoint:
    # a copy that gives every file new times (an unzipped run) is otherwise judged by run.json alone (N8)
    saved = os.path.getmtime(os.path.join(d, "world_final.sav"))
    stale = {n for n in ("run.txt", "report.html") if meta.get("checkpoints")
             and os.path.exists(os.path.join(d, n)) and os.path.getmtime(os.path.join(d, n)) < saved}
    if meta.get("reason") and meta.get("files") and not stale:
        raise SystemExit("already finished ({}): nothing to do".format(meta["reason"]))
    have = set(os.listdir(d)) - stale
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
