"""Take the fixed QA screenshots of the 3D view (docs/view/VISTA_3D_PLAN.md, gate 3).

    python tools/qa/shots3d.py [http://127.0.0.1:5000] [out_dir] [view ...]

Needs a running server (python play_server.py --spectate --no-browser). Uses the Chrome or Edge already on the
machine, headless, with WebGL in software (SwiftShader): no Playwright, nothing downloaded. Set C16_BROWSER to the
browser's path to choose one. Each view is /vista3d?shot=<view>, a fixed camera with turns paused, so two runs can
be compared. Software rendering is slow: a view can take a minute or two.

Writes v3d_<view>.png into out_dir (default logs/vista3d_shots, which git ignores). Like the 2D view, the page
plays the first turn if the server has not played one yet.
"""
import os
import shutil
import subprocess
import sys
import time

VIEWS = ["all", "plaza", "close", "harbour", "street", "follow", "back"]       # the cameras in static/vista3d/main.js, SHOTS

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
CANDIDATES = [
    os.environ.get("C16_BROWSER", ""),
    r"C:\Program Files\Google\Chrome\Application\chrome.exe",
    r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe",
    "/usr/bin/google-chrome", "/usr/bin/chromium", "/usr/bin/chromium-browser",
]


def browser() -> str:
    for c in CANDIDATES:
        if c and (os.path.isfile(c) or shutil.which(c)):
            return c
    sys.exit("No Chrome or Edge found: set C16_BROWSER to the browser's path.")


def shoot(exe: str, base: str, view: str, out_dir: str, wait_s: int = 240) -> bool:
    out = os.path.join(out_dir, f"v3d_{view}.png")
    if os.path.exists(out):
        os.remove(out)
    profile = os.path.join(out_dir, f"_profile_{view}")      # a profile of its own, so it never joins an open browser
    args = [exe, "--headless=new", "--use-angle=swiftshader", "--enable-unsafe-swiftshader", "--hide-scrollbars",
            f"--user-data-dir={profile}", "--window-size=1920,1080", "--virtual-time-budget=25000",
            f"--screenshot={out}", f"{base}/vista3d?shot={view}&season=dry&smap=4096"]   # and a shadow map of 4096: the data's 8192 is too slow to draw in software, so a shot's shadow edges are a little softer than the live view's   # the dry light, so two runs can be compared whatever the server's turn
    t0 = time.time()
    proc = subprocess.Popen(args, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    while time.time() - t0 < wait_s:
        if os.path.exists(out) and os.path.getsize(out) > 0:
            time.sleep(1)                                     # let the browser finish writing and close
            break
        time.sleep(1)
    if proc.poll() is None:
        proc.kill()
    ok = os.path.exists(out) and os.path.getsize(out) > 0
    print(f"{view:8s} {'ok' if ok else 'FAILED'}  {time.time() - t0:5.0f} s  {out if ok else ''}", flush=True)
    return ok


def main() -> int:
    args = sys.argv[1:]
    base = args.pop(0).rstrip("/") if args and args[0].startswith("http") else "http://127.0.0.1:5000"
    known = lambda v: v in VIEWS or (v.startswith("sheet") and v[5:].isdigit())      # sheetN: a page of the contact sheet
    out_dir = args.pop(0) if args and not known(args[0]) else os.path.join(ROOT, "logs", "vista3d_shots")
    views = [v for v in args if known(v)] or VIEWS
    out_dir = os.path.abspath(out_dir)                         # the browser hangs on a relative profile or screenshot path
    os.makedirs(out_dir, exist_ok=True)
    exe = browser()
    print(f"browser: {os.path.basename(exe)}  server: {base}  out: {out_dir}")
    failed = [v for v in views if not shoot(exe, base, v, out_dir)]
    return 1 if failed else 0


if __name__ == "__main__":
    sys.exit(main())
