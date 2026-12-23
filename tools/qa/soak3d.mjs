// A soak of the 3D view in a real, visible browser (docs/view/VISTA_PLAN.md C4 and gate 8): hours of turns with the
// sound on, the tab hidden part of every hour, and a map redraw on the hour.
//
//     node tools/qa/soak3d.mjs [http://127.0.0.1:5000] [minutes] [out_dir]
//
// Needs a running spectator server with turns enough for the length (at the page's 12 s a turn, five an hour per
// minute: python play_server.py --spectate --no-browser --start 1586 --map cartagena_real --turns 1200) and the
// Chrome or Edge already on the machine (C16_BROWSER chooses one). The window is a real one, with the browser's own
// throttling of a hidden tab left on: that is what a stream's machine does. C16_HIDE=a-b hides the page from minute a
// to minute b of every hour (default 20-30) by opening a blank tab in front of it; C16_MIN=a-b minimises the window
// in those minutes (default 35-45; "0-0" for none), as a window put away by hand is. In every other minute a window
// found minimised (by a hand on the machine) is restored, so a visible minute is a visible one. C16_WIN=x,y,w,h places
// the window. On Windows, Chrome marks a page hidden, and slows it, when other windows cover its window (run 3,
// 2026-12-22: the page hidden 160 minutes of 180 under the desktop's windows); the soak turns that off, so only its
// own hiding counts (C16_OCCLUDE=1 keeps it). A stream's browser wants the same switch, or a capture of a covered
// window freezes.
//
// Every minute a row in out_dir/soak.jsonl: hidden or not, the turn, frames (median and 95th percentile of three
// seconds, when visible), the page's memory, the page's elements, the renderer's geometries, textures, draw calls
// and triangles, the music's clock against the wall clock (its drift since the start), the short sounds told this
// minute by kind and any that started while one of the same kind still played (stacking), map redraws, page errors,
// the server's memory, how the page was hidden (how: tab, min or null) and the window's state. The summary gives the
// music clock's drift in seconds a minute for each way (drift_rate): the clock ran slow in a minimised window
// (2026-12-22, run 2). A picture every ten minutes while visible; at minute 50 of each hour one forced redraw of the
// map, its geometries before and after. At the end out_dir/soak_summary.json.
import { spawn, execSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

const args = process.argv.slice(2);
const BASE = (args[0] && args[0].startsWith('http') ? args.shift() : 'http://127.0.0.1:5000').replace(/\/$/, '');
const MINUTES = Number(args.shift() || 180);
const OUT = path.resolve(args.shift() || path.join('logs', 'soak3d'));
const PORT = 9361, WIN = (process.env.C16_WIN || '0,0,1536,960').split(',').map(Number);
const [HIDE_A, HIDE_B] = (process.env.C16_HIDE || '20-30').split('-').map(Number);
const [MIN_A, MIN_B] = (process.env.C16_MIN || '35-45').split('-').map(Number);
const REDRAW_AT = Number(process.env.C16_REDRAW || 50);
const exe = [process.env.C16_BROWSER, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(p => p && fs.existsSync(p));
if (!exe) { console.error("No Chrome or Edge found: set C16_BROWSER to the browser's path."); process.exit(2); }
fs.mkdirSync(OUT, { recursive: true });
const sleep = ms => new Promise(r => setTimeout(r, ms));

const chrome = spawn(exe, [`--window-position=${WIN[0]},${WIN[1]}`, `--window-size=${WIN[2]},${WIN[3]}`, `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${path.join(OUT, '_profile')}`, '--no-first-run', '--no-default-browser-check', '--autoplay-policy=no-user-gesture-required',
  '--use-angle=d3d11', '--enable-gpu', ...(process.env.C16_OCCLUDE === '1' ? [] : ['--disable-features=CalculateNativeWinOcclusion']), 'about:blank'], { stdio: 'ignore' });

let ws, id = 0, sess = null;
const pending = new Map(), errors = [];
const send = (method, params = {}, session = sess) => new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej });
  ws.send(JSON.stringify({ id: i, method, params, ...(session && !method.startsWith('Target.') ? { sessionId: session } : {}) })); });
const ev = async e => { const r = await send('Runtime.evaluate', { expression: e, returnByValue: true, awaitPromise: true });
  if (r.exceptionDetails) throw new Error(JSON.stringify(r.exceptionDetails).slice(0, 300)); return r.result.value; };
const shot = async name => { const r = await send('Page.captureScreenshot', { format: 'jpeg', quality: 85 }); fs.writeFileSync(path.join(OUT, name + '.jpg'), Buffer.from(r.data, 'base64')); };

function serverMB() {
  const port = BASE.split(':').pop();
  try {
    const out = execSync(`powershell -NoProfile -Command "(Get-NetTCPConnection -LocalPort ${port} -State Listen | Select-Object -First 1).OwningProcess | ForEach-Object { (Get-Process -Id $_).WorkingSet64 }"`, { encoding: 'utf8' });
    return Math.round(Number(out.trim()) / 1048576) || null;
  } catch (e) { return null; }
}

// installed once in the page: the short sounds as they are told, and which started over one of their own kind
const HOOK = `(() => {
  if (window.__soak) return 'again';
  const S = window.__soak = { told: {}, stacked: {}, playing: {} };
  performance.setResourceTimingBufferSize(100000);
  const f = window.Ambience && Ambience.onSound;
  if (window.Ambience) Ambience.onSound = (kind, inS, len, place) => {
    const at = performance.now() / 1000 + inS, end = at + (len || 0), p = S.playing[kind];
    S.told[kind] = (S.told[kind] || 0) + 1;
    if (p && at < p - 0.05) S.stacked[kind] = (S.stacked[kind] || 0) + 1;
    S.playing[kind] = Math.max(p || 0, end);
    return f ? f(kind, inS, len, place) : undefined;
  };
  return f ? 'hooked' : 'no page hook';
})()`;
const ROW = `new Promise(done => {
  const S = window.__soak, M = window.__mesh ? window.__mesh() : null, info = M && M.renderer.info;
  const take = frames => {
    const told = S.told, stacked = S.stacked; S.told = {}; S.stacked = {};
    done({ hidden: document.hidden, turn: window.__light ? window.__light().turn : null, fps: Number(document.body.dataset.fps) || null, frames,
      heapMB: performance.memory ? Math.round(performance.memory.usedJSHeapSize / 1048576) : null, nodes: document.getElementsByTagName('*').length,
      geo: info && info.memory.geometries, tex: info && info.memory.textures, calls: info && info.render.calls, tris: info && info.render.triangles,
      music: window.Music && Music.debug ? Music.debug() : null, pageNow: Date.now(), musicState: window.Music ? Music.state() : null,
      amb: window.Ambience && Ambience.state ? Ambience.state() : null, told, stacked,
      maps: performance.getEntriesByType('resource').filter(e => e.name.includes('/api/spectate/map')).length, rebuild: window.__rebuild || null });
  };
  if (document.hidden) return take(null);
  const t = []; let last = performance.now(); const end = last + 3000;
  const f = now => { t.push(now - last); last = now; if (now < end) requestAnimationFrame(f); else { t.sort((a, b) => a - b); take({ median: +t[t.length >> 1].toFixed(1), p95: +t[Math.floor(t.length * 0.95)].toFixed(1), n: t.length }); } };
  requestAnimationFrame(f);
  setTimeout(() => take(null), 8000);                                  // frames stopped (the window covered): take the row anyway
})`;

try {
  for (let i = 0; i < 60 && !ws; i++) {
    try { const v = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json(); ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; }); }
    catch (e) { ws = null; await sleep(500); }
  }
  ws.onmessage = e => { const m = JSON.parse(e.data), p = m.id && pending.get(m.id);
    if (p) { pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); }
    else if (m.method === 'Runtime.exceptionThrown') errors.push({ at: new Date().toISOString(), text: (m.params.exceptionDetails.exception?.description || m.params.exceptionDetails.text || '').slice(0, 400) }); };
  const page = (await send('Target.getTargets')).targetInfos.find(x => x.type === 'page');
  sess = (await send('Target.attachToTarget', { targetId: page.targetId, flatten: true })).sessionId;
  await send('Page.enable'); await send('Runtime.enable');
  await send('Page.navigate', { url: BASE + '/vista3d?probe=1' });
  for (let i = 0; i < 240; i++) { await sleep(500); try { if (await ev("document.body.dataset.ready === '1'")) break; } catch (e) { /* loading */ } }
  await sleep(5000);
  if ((await ev('window.Music ? Music.state() : "none"')) !== 'on') {   // the sound waits for a click on some machines: one click on the sky
    await send('Input.dispatchMouseEvent', { type: 'mousePressed', x: 40, y: 120, button: 'left', clickCount: 1 });
    await send('Input.dispatchMouseEvent', { type: 'mouseReleased', x: 40, y: 120, button: 'left', clickCount: 1 });
    await sleep(2000);
  }
  console.log('hook', await ev(HOOK), 'music', await ev('window.Music ? Music.state() : "none"'));
  const log = fs.createWriteStream(path.join(OUT, 'soak.jsonl'));
  const t0 = Date.now(); let music0 = null, blank = null, rows = [];
  for (let m = 0; m <= MINUTES; m++) {
    while (Date.now() < t0 + m * 60000) await sleep(500);
    const inHour = m % 60, hide = inHour >= HIDE_A && inHour < HIDE_B, mini = inHour >= MIN_A && inHour < MIN_B;
    if (hide && !blank) blank = (await send('Target.createTarget', { url: 'about:blank' })).targetId;      // a tab in front: the page is hidden
    if (!hide && blank) { await send('Target.closeTarget', { targetId: blank }); blank = null; await send('Target.activateTarget', { targetId: page.targetId }); await sleep(1500); }
    let win = null, restored = false;
    try {
      const { windowId } = await send('Browser.getWindowForTarget', { targetId: page.targetId }, null);
      win = (await send('Browser.getWindowBounds', { windowId }, null)).bounds.windowState;
      if (mini && win !== 'minimized') { await send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'minimized' } }, null); win = 'minimized'; await sleep(1500); }
      if (!mini && win === 'minimized') {                              // put away by hand, or the end of a minimised spell: back in view
        await send('Browser.setWindowBounds', { windowId, bounds: { windowState: 'normal' } }, null); restored = true; win = 'normal';
        if (!blank) await send('Target.activateTarget', { targetId: page.targetId });
        await sleep(1500);
      }
    } catch (e) { win = 'unknown: ' + String(e.message).slice(0, 80); }
    let r;
    try { r = await ev(ROW); } catch (e) { r = { failed: String(e.message).slice(0, 200) }; }
    const wall = (Date.now() - t0) / 1000;
    const at = r.pageNow ? (r.pageNow - t0) / 1000 : wall;            // the music's clock and the wall's, read in the page at one moment
    if (r.music && music0 == null) music0 = { t: r.music.t, wall: at };
    const row = { min: m, wall_s: Math.round(wall), how: mini ? 'min' : hide ? 'tab' : null, win, restored, ...r, drift_s: r.music && music0 ? +((r.music.t - music0.t) - (at - music0.wall)).toFixed(2) : null,
                  errors: errors.length, serverMB: serverMB() };
    if (inHour === REDRAW_AT) {
      try { row.redraw = await ev('(async () => { const i = window.__mesh().renderer.info.memory, b = { geo: i.geometries, tex: i.textures }; const r = await window.__redraw(); return { before: b, after: { geo: i.geometries, tex: i.textures }, ms: r.all }; })()'); }
      catch (e) { row.redraw = { failed: String(e.message).slice(0, 200) }; }
    }
    if (m % 10 === 0 && !row.hidden) await shot('min' + String(m).padStart(3, '0'));
    rows.push(row); log.write(JSON.stringify(row) + '\n');
    console.log(m, row.hidden ? 'hidden (' + (row.how || 'not by the soak') + ')' : 'shown', row.restored ? 'restored' : '', 'turn', row.turn, 'heap', row.heapMB, 'geo', row.geo, 'drift', row.drift_s, 'p95', row.frames && row.frames.p95, 'errors', row.errors, 'server', row.serverMB);
  }
  log.end();
  const seen = rows.filter(r => !r.failed), vis = seen.filter(r => r.frames);
  const rate = {};                                                    // the music clock's drift a minute, by the way the minute before was spent
  for (let i = 1; i < seen.length; i++) { const a = seen[i - 1], b = seen[i]; if (a.drift_s == null || b.drift_s == null) continue;
    const k = a.how || (a.hidden ? 'hidden, not by the soak' : 'shown'), q = rate[k] = rate[k] || { minutes: 0, s: 0 }; q.minutes++; q.s += b.drift_s - a.drift_s; }
  for (const q of Object.values(rate)) q.s_per_min = +(q.s / q.minutes).toFixed(3);
  const tally = k => seen.reduce((a, r) => { for (const [x, n] of Object.entries(r[k] || {})) a[x] = (a[x] || 0) + n; return a; }, {});
  const sum = { base: BASE, minutes: MINUTES, hide: [HIDE_A, HIDE_B], minimise: [MIN_A, MIN_B], restored: rows.filter(r => r.restored).map(r => r.min), turns: [seen[0]?.turn, seen.at(-1)?.turn], rows: rows.length, failed_rows: rows.length - seen.length,
    heapMB: { first: seen[0]?.heapMB, last: seen.at(-1)?.heapMB, max: Math.max(...seen.map(r => r.heapMB || 0)) },
    geo: { first: seen[0]?.geo, last: seen.at(-1)?.geo, max: Math.max(...seen.map(r => r.geo || 0)) }, tex: { first: seen[0]?.tex, last: seen.at(-1)?.tex },
    nodes: { first: seen[0]?.nodes, last: seen.at(-1)?.nodes }, serverMB: { first: seen[0]?.serverMB, last: seen.at(-1)?.serverMB },
    drift_s: { last: seen.at(-1)?.drift_s, worst: Math.max(...seen.map(r => Math.abs(r.drift_s || 0))) }, drift_rate: rate,
    frames_p95: { median: vis.length ? vis.map(r => r.frames.p95).sort((a, b) => a - b)[vis.length >> 1] : null, worst: Math.max(...vis.map(r => r.frames.p95)) },
    songs: [seen[0]?.music?.song, seen.at(-1)?.music?.song], told: tally('told'), stacked: tally('stacked'),
    redraws: rows.filter(r => r.redraw).map(r => ({ min: r.min, ...r.redraw })), maps_fetched: seen.at(-1)?.maps, errors };
  fs.writeFileSync(path.join(OUT, 'soak_summary.json'), JSON.stringify(sum, null, 1));
  console.log(JSON.stringify(sum, null, 1));
} finally { try { ws.close(); } catch (e) { /* closed */ } chrome.kill(); }
