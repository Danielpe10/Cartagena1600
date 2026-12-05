"""Finish a run record whose ending was cut off (window closed, process killed), from its world_final.sav.

    python tools/finish_run.py logs/runs/<run folder>

Writes the missing run.txt, report.html and summary.md into the run's own folder and gives run.json its reason; the
save itself is kept as it is.  The brain's thoughts and the journal/decisions slices cannot be recovered (they were
in the stopped server's memory); run.json says so in "errors".  First used 2026-12-04 on a 190-turn run."""
import datetime, json, os, sys, threading
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [ROOT, os.path.join(ROOT, 'cerebro')]
import run_record
from engine import SimEngine
d = os.path.abspath(sys.argv[1])
sim = SimEngine.load(os.path.join(d, 'world_final.sav'))
rec = run_record.RunRecorder.__new__(run_record.RunRecorder)
rec.sim, rec.folder, rec.thoughts, rec.brain_status = sim, d, None, None
rec._lock, rec._done, rec._slices = threading.Lock(), False, {}
rec.meta = json.load(open(os.path.join(d, 'run.json'), encoding='utf-8'))
rec.meta.setdefault('errors', []); rec.meta.setdefault('checkpoints', [])
rec._started = datetime.datetime.fromisoformat(rec.meta['started'])
rec._try = lambda name, fn, _t=rec._try: None if name == 'world_final.sav' else _t(name, fn)   # keep the original save
rec.meta['errors'].append('ending cut off; finished from world_final.sav on ' +
                          datetime.datetime.now().isoformat(timespec='seconds') + ' (thoughts and journal slices lost)')
print(rec._write_all('server stopped (ending finished afterwards from world_final.sav)', final=True))
