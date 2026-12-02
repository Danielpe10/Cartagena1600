"""Run the spectator view for a long time and record whether it holds up.

    python tools/qa/soak.py [http://127.0.0.1:5000] [minutes] [out_dir]

Needs a running server started with enough turns (python play_server.py --spectate --no-browser --turns 600 ...)
and Playwright with Chrome/Chromium.  Every minute it records, in out_dir/soak.jsonl: frames per second, the page's
memory, ground pieces held, people on screen and in town, people standing on a tile nobody can walk on, people who
have not moved in three minutes while on an errand, the music clock against the wall clock, page errors, and the
server's memory.  Every ten minutes a screenshot.  At the end, out_dir/soak_summary.json.
"""
import asyncio
import json
import os
import subprocess
import sys
import time

PROBE = """() => new Promise(done => {
  let n = 0; const t0 = performance.now();
  const tick = () => { n++; if (performance.now() - t0 < 3000) requestAnimationFrame(tick); else finish(); };
  const finish = () => {
    const off = [], at = {};
    for (const a of [...crowd, ...actors.values()]) {
      const c = Math.round(a.x), r = Math.round(a.y);
      if (!(c >= 0 && r >= 0 && c < COLS && r < ROWS && walk[r * COLS + c])) off.push(a.name);
    }
    for (const a of actors.values()) at[a.name] = [Math.round(a.x * 10) / 10, Math.round(a.y * 10) / 10, a.errand || ''];
    done({ fps: n / ((performance.now() - t0) / 1000), heap: performance.memory ? performance.memory.usedJSHeapSize : null,
           chunks: chunks.size, crowd: crowd.length, actors: actors.size, off_walk: off.length, off_names: off.slice(0, 5),
           turn: state && state.turn, music: window.Music && Music.debug ? Music.debug() : null, zoom: cam.z, at });
  };
  requestAnimationFrame(tick);
})"""


def server_rss(port):
    try:
        out = subprocess.run(["ps", "-eo", "rss,args"], capture_output=True, text=True).stdout
        return max((int(l.split()[0]) for l in out.splitlines() if "play_server.py" in l and str(port) in l), default=None)
    except Exception:
        return None


async def main(base, minutes, out):
    from playwright.async_api import async_playwright
    os.makedirs(out, exist_ok=True)
    port = base.rsplit(":", 1)[-1]
    log = open(os.path.join(out, "soak.jsonl"), "w")
    errors = []
    async with async_playwright() as p:
        kw = {"args": ["--no-sandbox", "--autoplay-policy=no-user-gesture-required"]}
        if os.path.exists("/usr/bin/google-chrome"):
            kw["executable_path"] = "/usr/bin/google-chrome"
        b = await p.chromium.launch(**kw)
        pg = await b.new_page(viewport={"width": 1920, "height": 1080})
        pg.on("pageerror", lambda e: errors.append(str(e)[:300]))
        await pg.goto(base + "/spectate?speed=12&panel=0")
        await pg.wait_for_timeout(10000)
        t0, wall0, music0, last = time.time(), None, None, {}
        stuck_since, rows = {}, []
        for k in range(int(minutes) + 1):
            m = await pg.evaluate(PROBE)
            now = time.time()
            mu = m.get("music") or {}
            if mu.get("t") is not None and music0 is None:
                wall0, music0 = now, mu["t"]
            drift = (mu["t"] - music0) - (now - wall0) if music0 is not None and mu.get("t") is not None else None
            stuck = []
            for name, (x, y, errand) in m["at"].items():
                moving = errand not in ("work", "home", "")
                if name in last and last[name][:2] == [x, y] and moving:
                    stuck_since.setdefault(name, k)
                    if k - stuck_since[name] >= 3:
                        stuck.append(name)
                else:
                    stuck_since.pop(name, None)
                last[name] = [x, y, errand]
            row = {"minute": k, "fps": round(m["fps"], 1), "heap_mb": round(m["heap"] / 1e6, 1) if m["heap"] else None,
                   "chunks": m["chunks"], "crowd": m["crowd"], "actors": m["actors"], "off_walk": m["off_walk"],
                   "off_names": m["off_names"], "stuck": stuck, "turn": m["turn"], "zoom": round(m["zoom"], 2),
                   "music": mu, "music_drift_s": round(drift, 2) if drift is not None else None,
                   "server_rss_mb": round((server_rss(port) or 0) / 1024, 1), "errors": len(errors)}
            rows.append(row)
            log.write(json.dumps(row) + "\n"); log.flush()
            print(json.dumps({k2: row[k2] for k2 in ("minute", "fps", "heap_mb", "chunks", "off_walk", "turn", "music_drift_s", "server_rss_mb", "errors")}), flush=True)
            if k % 10 == 0:
                await pg.screenshot(path=os.path.join(out, "soak_%03d.png" % k))
            if k < minutes:
                await pg.wait_for_timeout(max(1000, int((t0 + 60 * (k + 1) - time.time()) * 1000)))
        await b.close()
    fps = [r["fps"] for r in rows[1:]] or [0]
    heap = [r["heap_mb"] for r in rows if r["heap_mb"]] or [0]
    summary = {"minutes": minutes, "fps_min": min(fps), "fps_median": sorted(fps)[len(fps) // 2],
               "heap_start_mb": heap[0], "heap_end_mb": heap[-1], "heap_max_mb": max(heap),
               "turns": [rows[0]["turn"], rows[-1]["turn"]],
               "music": rows[-1]["music"], "music_drift_end_s": rows[-1]["music_drift_s"],
               "off_walk_max": max(r["off_walk"] for r in rows), "stuck_names": sorted({n for r in rows for n in r["stuck"]}),
               "server_rss_mb": [rows[0]["server_rss_mb"], rows[-1]["server_rss_mb"]], "page_errors": errors[:10]}
    json.dump(summary, open(os.path.join(out, "soak_summary.json"), "w"), indent=2)
    print("SUMMARY", json.dumps(summary))


if __name__ == "__main__":
    asyncio.run(main(sys.argv[1] if len(sys.argv) > 1 else "http://127.0.0.1:5000",
                     float(sys.argv[2]) if len(sys.argv) > 2 else 60,
                     sys.argv[3] if len(sys.argv) > 3 else "qa_soak"))
