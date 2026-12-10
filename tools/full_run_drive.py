"""Drives a live run to its last turn with nobody watching.

The spectator page steps the run only while its browser tab is on screen. This steps it instead: when the turn has
not moved for STALL seconds and the brain has made no new call for QUIET seconds. A visible page (one turn every 25 s)
is always first, so the two never step the same turn. It also asks Windows not to sleep while it runs.
Ends at the server's "run is over" answer (409), or on an alarm: the budget reached, the model failing, the server gone.

  python full_run_drive.py [port] [stall seconds] [quiet seconds]
"""
import ctypes, json, sys, time, urllib.error, urllib.request

PORT = int(sys.argv[1]) if len(sys.argv) > 1 else 5000
STALL = float(sys.argv[2]) if len(sys.argv) > 2 else 40.0
QUIET = float(sys.argv[3]) if len(sys.argv) > 3 else 10.0
BASE = "http://127.0.0.1:{}/api/spectate/".format(PORT)

try:        # ES_CONTINUOUS | ES_SYSTEM_REQUIRED: no sleep while this runs (closing the lid still sleeps)
    ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)
except Exception:
    pass


def state():
    with urllib.request.urlopen(BASE + "state", timeout=60) as r:
        return json.load(r)


def step():
    req = urllib.request.Request(BASE + "step", data=b"", method="POST")
    try:
        with urllib.request.urlopen(req, timeout=600) as r:
            return r.status
    except urllib.error.HTTPError as e:
        return e.code


def say(*a):
    print(time.strftime("%H:%M:%S"), *a, flush=True)


turn, calls, moved, called, fails, mine, started = None, None, time.time(), time.time(), 0, 0, time.time()
while True:
    try:
        d = state()
        fails = 0
    except Exception as e:
        fails += 1
        if fails >= 6:
            say("ALARM the server does not answer:", e)
            sys.exit(2)
        time.sleep(15)
        continue
    b = d.get("brain") or {}
    now = time.time()
    if b.get("calls") != calls:
        calls, called = b.get("calls"), now
    if d.get("turn") != turn:
        turn, moved = d.get("turn"), now
        say("turn {} (year {}) | {:.0f} min | cost {:.2f} of {} USD | calls {} failed {} | cast turns missed {} | orders {} taken, {} refused".format(
            turn, d.get("year"), (now - started) / 60, b.get("cost_usd") or 0, b.get("budget_usd"), b.get("calls"), b.get("errors"),
            b.get("cast_turns_missed"), b.get("actions_applied"), b.get("actions_rejected")))
    if b.get("budget_stopped"):
        say("ALARM the budget is reached: the cast has stopped thinking. Stop the server with Ctrl+C in its window.")
        sys.exit(3)
    if (b.get("errors") or 0) >= 10:
        say("ALARM the model has failed {} times: {}".format(b.get("errors"), b.get("last_error")))
        sys.exit(4)
    if d.get("ready", True) and now - moved >= STALL and now - called >= QUIET:
        code = step()
        if code == 409:
            say("END the run is over at turn {}. The record is being written; wait for 'Partida guardada' in the server's window.".format(turn))
            sys.exit(0)
        if code != 200:
            say("ALARM the step answered", code)
            sys.exit(5)
        mine += 1
        continue
    time.sleep(5)
