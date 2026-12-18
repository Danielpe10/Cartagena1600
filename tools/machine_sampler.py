# -*- coding: utf-8 -*-
"""tools/machine_sampler.py -- what the machine was doing while a local model played.

    python tools/machine_sampler.py <file.jsonl> [--every 10]

One JSON line every few seconds until it is stopped: processor load and clock speed, the busiest programs, free
memory, mains or battery, and the graphics card's load, temperature, memory and reasons for slowing. A local model
that suddenly writes at a quarter of its speed (14 December 2026, 22:33 to 22:57) left nothing to say why; this is
what would have said. Windows only for the processor and memory part (ctypes, no package to install); the
graphics part needs nvidia-smi. It records program names, never their paths or their owner.
"""
import argparse, ctypes, json, os, subprocess, sys, time
from ctypes import wintypes

WINDOWS = sys.platform == "win32"


class _FT(ctypes.Structure):
    _fields_ = [("lo", wintypes.DWORD), ("hi", wintypes.DWORD)]


def _n(ft):
    return (ft.hi << 32) | ft.lo


class _Mem(ctypes.Structure):
    _fields_ = [("dwLength", wintypes.DWORD), ("dwMemoryLoad", wintypes.DWORD), ("ullTotalPhys", ctypes.c_uint64),
                ("ullAvailPhys", ctypes.c_uint64), ("ullTotalPageFile", ctypes.c_uint64), ("ullAvailPageFile", ctypes.c_uint64),
                ("ullTotalVirtual", ctypes.c_uint64), ("ullAvailVirtual", ctypes.c_uint64), ("ullAvailExtendedVirtual", ctypes.c_uint64)]


class _Power(ctypes.Structure):
    _fields_ = [("ACLineStatus", ctypes.c_ubyte), ("BatteryFlag", ctypes.c_ubyte), ("BatteryLifePercent", ctypes.c_ubyte),
                ("SystemStatusFlag", ctypes.c_ubyte), ("BatteryLifeTime", wintypes.DWORD), ("BatteryFullLifeTime", wintypes.DWORD)]


class _Proc(ctypes.Structure):          # PROCESSOR_POWER_INFORMATION
    _fields_ = [("Number", wintypes.ULONG), ("MaxMhz", wintypes.ULONG), ("CurrentMhz", wintypes.ULONG),
                ("MhzLimit", wintypes.ULONG), ("MaxIdleState", wintypes.ULONG), ("CurrentIdleState", wintypes.ULONG)]


def system_times():
    idle, kern, user = _FT(), _FT(), _FT()
    ctypes.windll.kernel32.GetSystemTimes(ctypes.byref(idle), ctypes.byref(kern), ctypes.byref(user))
    return _n(idle), _n(kern) + _n(user)                  # kernel time includes idle


def memory():
    m = _Mem(); m.dwLength = ctypes.sizeof(_Mem)
    ctypes.windll.kernel32.GlobalMemoryStatusEx(ctypes.byref(m))
    gb = 1024.0 ** 3
    return {"ram_free_gb": round(m.ullAvailPhys / gb, 1), "ram_total_gb": round(m.ullTotalPhys / gb, 1),
            "commit_free_gb": round(m.ullAvailPageFile / gb, 1)}


def power():
    p = _Power()
    ctypes.windll.kernel32.GetSystemPowerStatus(ctypes.byref(p))
    return {"mains": {0: False, 1: True}.get(p.ACLineStatus), "battery_pct": None if p.BatteryLifePercent == 255 else int(p.BatteryLifePercent)}


def clock():
    """The processor's clock now against its top speed, over all cores: a low share is the machine holding back."""
    n = os.cpu_count() or 1
    buf = (_Proc * n)()
    if ctypes.windll.powrprof.CallNtPowerInformation(11, None, 0, ctypes.byref(buf), ctypes.sizeof(buf)) != 0:
        return {}
    cur, top, lim = [b.CurrentMhz for b in buf], [b.MaxMhz for b in buf], [b.MhzLimit for b in buf]
    return {"mhz_mean": round(sum(cur) / n), "mhz_min": min(cur), "mhz_top": max(top), "mhz_limit_min": min(lim)}


class _Value(ctypes.Structure):
    _fields_ = [("CStatus", wintypes.DWORD), ("doubleValue", ctypes.c_double)]


class Speed:
    """The processor's speed as a share of its nominal speed, from Windows' own counter (over 100 when boosted,
    well under it when the machine holds back for heat or power). The clock figures above read the same at idle
    and at work on some processors; this one moves."""
    def __init__(self):
        self.query, self.counter, self.ok = wintypes.HANDLE(), wintypes.HANDLE(), False
        try:
            pdh = ctypes.windll.pdh
            if pdh.PdhOpenQueryW(None, 0, ctypes.byref(self.query)) == 0 and pdh.PdhAddEnglishCounterW(
                    self.query, r"\Processor Information(_Total)\% Processor Performance", 0, ctypes.byref(self.counter)) == 0:
                pdh.PdhCollectQueryData(self.query)
                self.ok = True
        except Exception:
            pass

    def read(self):
        if not self.ok:
            return {}
        try:
            v = _Value()
            ctypes.windll.pdh.PdhCollectQueryData(self.query)
            if ctypes.windll.pdh.PdhGetFormattedCounterValue(self.counter, 0x200, None, ctypes.byref(v)) == 0:
                return {"cpu_speed_pct": round(v.doubleValue, 1)}
        except Exception:
            pass
        return {}


def process_times():
    """{pid: (name, processor time in 100 ns)} for the processes this user may ask about."""
    k32, psapi = ctypes.windll.kernel32, ctypes.windll.psapi
    k32.OpenProcess.restype = wintypes.HANDLE
    ids = (wintypes.DWORD * 4096)(); got = wintypes.DWORD()
    psapi.EnumProcesses(ctypes.byref(ids), ctypes.sizeof(ids), ctypes.byref(got))
    out = {}
    for pid in ids[: got.value // ctypes.sizeof(wintypes.DWORD)]:
        h = k32.OpenProcess(0x1000, False, pid)              # PROCESS_QUERY_LIMITED_INFORMATION
        if not h:
            continue
        try:
            c, e, k, u = _FT(), _FT(), _FT(), _FT()
            if not k32.GetProcessTimes(wintypes.HANDLE(h), ctypes.byref(c), ctypes.byref(e), ctypes.byref(k), ctypes.byref(u)):
                continue
            name = ctypes.create_unicode_buffer(520); size = wintypes.DWORD(520)
            k32.QueryFullProcessImageNameW(wintypes.HANDLE(h), 0, name, ctypes.byref(size))
            out[pid] = (os.path.basename(name.value) or "?", _n(k) + _n(u))      # the name only, never the path
        finally:
            k32.CloseHandle(wintypes.HANDLE(h))
    return out


def alive(pid):
    """Whether the process is still running (so that the sampler does not outlive a run that was killed)."""
    if not WINDOWS:
        try:
            os.kill(pid, 0)
            return True
        except OSError:
            return False
    k32 = ctypes.windll.kernel32
    k32.OpenProcess.restype = wintypes.HANDLE
    h = k32.OpenProcess(0x1000, False, pid)
    if not h:
        return False
    try:
        code = wintypes.DWORD()
        return bool(k32.GetExitCodeProcess(wintypes.HANDLE(h), ctypes.byref(code))) and code.value == 259     # STILL_ACTIVE
    finally:
        k32.CloseHandle(wintypes.HANDLE(h))


def gpu():
    q = "utilization.gpu,temperature.gpu,memory.used,memory.total,power.draw,clocks_throttle_reasons.active"
    try:
        line = subprocess.run(["nvidia-smi", "--query-gpu=" + q, "--format=csv,noheader,nounits"],
                              capture_output=True, text=True, timeout=8).stdout.strip().splitlines()[0]
        v = [x.strip() for x in line.split(",")]
        num = lambda x: None if not x or x.startswith("[") or x == "N/A" else float(x)
        return {"gpu_load_pct": num(v[0]), "gpu_temp_c": num(v[1]), "gpu_mem_used_mb": num(v[2]), "gpu_mem_total_mb": num(v[3]),
                "gpu_power_w": num(v[4]), "gpu_throttle": v[5] if len(v) > 5 else ""}
    except Exception:
        return {}


def sample(prev, speed=None):
    """One row and the state the next row is measured against."""
    now = time.time()
    row = {"time": time.strftime("%Y-%m-%d %H:%M:%S")}
    state = {"t": now}
    if WINDOWS:
        idle, total = system_times()
        procs = process_times()
        state.update({"idle": idle, "total": total, "procs": procs})
        if prev:
            d_total = max(1, total - prev["total"])
            row["cpu_load_pct"] = round(100.0 * (1 - (idle - prev["idle"]) / d_total), 1)
            cores = os.cpu_count() or 1
            wall = max(0.001, now - prev["t"]) * 1e7 * cores
            busy = sorted(((t - prev["procs"][pid][1], name) for pid, (name, t) in procs.items() if pid in prev["procs"]), reverse=True)
            row["busiest"] = [{"name": name, "cpu_pct": round(100.0 * d / wall, 1)} for d, name in busy[:5] if d > 0]
        row.update(speed.read() if speed else {}); row.update(clock()); row.update(memory()); row.update(power())
    row.update(gpu())
    return row, state


def main():
    ap = argparse.ArgumentParser(description=__doc__.split("\n")[0])
    ap.add_argument("out")
    ap.add_argument("--every", type=float, default=10.0)
    ap.add_argument("--samples", type=int, default=0, help="stop after this many rows (0: run until stopped)")
    ap.add_argument("--parent", type=int, default=0, help="stop when the process with this id is gone")
    args = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(args.out)) or ".", exist_ok=True)
    prev, n = None, 0
    speed = Speed() if WINDOWS else None
    if WINDOWS:
        _row, prev = sample(None)
        time.sleep(min(1.0, args.every))
    while True:
        row, prev = sample(prev, speed)
        with open(args.out, "a", encoding="utf-8") as f:
            f.write(json.dumps(row, ensure_ascii=False) + "\n")
        n += 1
        if args.samples and n >= args.samples:
            return
        if args.parent and not alive(args.parent):
            return
        time.sleep(args.every)


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        pass
