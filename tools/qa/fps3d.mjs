// Measure the 3D view's frame time on this machine's graphics chip (docs/VISTA_3D_PLAN.md, section 13).
//
//     node tools/qa/fps3d.mjs [http://127.0.0.1:5000] [set] [out_dir]
//
// Needs a running server (python play_server.py --spectate --no-browser), Node 22 or later, and the Chrome or Edge
// already on the machine (C16_BROWSER chooses one). Nothing is downloaded. The browser runs headless with its own
// profile, on the real graphics chip, with the frame cap off, so the gap between frames is the cost of a frame.
// Each row opens /vista3d with perf=1 and one switch changed (static/vista3d/main.js reads them), waits three
// seconds, then samples eight. Sets: "compare" (shadow drawn once against every frame, each view), "causes" (one
// cost switched off at a time), "quick", "corners" (the darkened corners on and off), "sea" (the sea's edge on and off), "smoke" (smoke and crews on and off; the "ruins" rows want a server started with --start 1586 in its first four turns), "boats" (the bay's boats and two ships on and off; wants the real map). Writes fps3d_<set>.json into out_dir (default logs/vista3d_fps, ignored).
//
// Read the rows against each other, never alone: a hidden browser with no frame cap is faster than a visible one,
// and the same row can move by a third between runs as the machine warms up. All pages are paused (auto=0) except
// the row named "turns arriving", which plays turns on the server it is pointed at.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const BASE = (args[0] && args[0].startsWith('http') ? args.shift() : 'http://127.0.0.1:5000').replace(/\/$/, '');
const SET = args.shift() || 'compare';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.resolve(args.shift() || path.join(ROOT, 'logs', 'vista3d_fps'));
const PORT = 9347;
const SMALL = { w: 1366, h: 768 };

const SETS = {
  boats: [['boats and two ships, harbour', 'at=180,290,34&ship=2'], ['no boats, harbour', 'boats=0&at=180,290,34'], ['boats, whole city', 'view=all'], ['no boats, whole city', 'boats=0&view=all'], ['boats and two ships, harbour again', 'at=180,290,34&ship=2'], ['no boats, harbour again', 'boats=0&at=180,290,34']],
  smoke: [['smoke, plaza', ''], ['no smoke, plaza', 'smoke=0'], ['smoke, ruins', 'at=84,270,30'], ['no smoke, ruins', 'smoke=0&at=84,270,30'], ['smoke, whole city', 'view=all'], ['no smoke, whole city', 'smoke=0&view=all'], ['smoke, plaza again', ''], ['no smoke, plaza again', 'smoke=0']],
  sea: [['sea edge, harbour', 'view=harbour'], ['no sea edge, harbour', 'sea=0&view=harbour'], ['sea edge, whole city', 'view=all'], ['no sea edge, whole city', 'sea=0&view=all'], ['sea edge, plaza', ''], ['no sea edge, plaza', 'sea=0'], ['sea edge, harbour again', 'view=harbour'], ['no sea edge, harbour again', 'sea=0&view=harbour']],   // shallows, foam and swell on and off (weather.sea)
  corners: [['corners, plaza', ''], ['no corners, plaza', 'corners=0'], ['corners, close', 'view=close'], ['no corners, close', 'corners=0&view=close'], ['corners, whole city', 'view=all'], ['no corners, whole city', 'corners=0&view=all'], ['corners, plaza again', ''], ['no corners, plaza again', 'corners=0']],   // the darkened corners on and off (light.corners)
  quick: [['once, plaza', ''], ['every frame, plaza', 'shadows=frame'], ['no shadows, plaza', 'shadows=off']],
  compare: [
    ['every frame, plaza', 'shadows=frame'], ['once, plaza', ''],
    ['every frame, whole city', 'shadows=frame&view=all'], ['once, whole city', 'view=all'],
    ['every frame, close', 'shadows=frame&view=close'], ['once, close', 'view=close'],
    ['every frame, street', 'shadows=frame&view=street'], ['once, street', 'view=street'],
    ['every frame, crowd 300', 'shadows=frame&crowd=300'], ['once, crowd 300', 'crowd=300'],
    ['every frame, 1366x768', 'shadows=frame', SMALL], ['once, 1366x768', '', SMALL],
    ['every frame, plaza again', 'shadows=frame'], ['once, plaza again', ''],
  ],
  causes: [
    ['baseline plaza', ''], ['no shadows', 'shadows=off'], ['shadow every frame', 'shadows=frame'],
    ['crowd 0', 'crowd=0'], ['crowd 300', 'crowd=300'], ['crowd 0, no shadows', 'crowd=0&shadows=off'],
    ['half resolution', 'px=0.5'], ['labels off', 'labels=0'], ['people not moved', 'move=0'],
    ['whole city', 'view=all'], ['whole city, no shadows', 'view=all&shadows=off'],
    ['turns arriving', 'speed=3&auto=1', { secs: 20 }], ['baseline plaza again', ''],
  ],
};
if (!SETS[SET]) { console.error('Unknown set: ' + SET + '. One of: ' + Object.keys(SETS).join(', ')); process.exit(2); }

const exe = [process.env.C16_BROWSER, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium',
  '/usr/bin/chromium-browser'].find(p => p && fs.existsSync(p));
if (!exe) { console.error("No Chrome or Edge found: set C16_BROWSER to the browser's path."); process.exit(2); }
fs.mkdirSync(OUT, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = spawn(exe, ['--headless=new', `--remote-debugging-port=${PORT}`, `--user-data-dir=${path.join(OUT, '_profile')}`,
  '--no-first-run', '--disable-gpu-vsync', '--disable-frame-rate-limit', '--disable-background-timer-throttling',
  '--disable-renderer-backgrounding', '--hide-scrollbars', '--window-size=1920,1080', '--use-angle=d3d11', '--enable-gpu',
  '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });
let ws, id = 0;
const pending = new Map();
function send(method, params = {}) {
  return new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params })); });
}
async function ev(expression) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true });
  if (r.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.exceptionDetails).slice(0, 200));
  return r.result.value;
}
async function connect() {
  for (let i = 0; i < 40; i++) {
    try {
      const page = (await (await fetch(`http://127.0.0.1:${PORT}/json`)).json()).find(t => t.type === 'page');
      if (page) { ws = new WebSocket(page.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; }); return; }
    } catch (e) { /* the browser is still starting */ }
    await sleep(500);
  }
  throw new Error('the browser did not answer on port ' + PORT);
}
function summary(gaps) {
  const s = [...gaps].sort((a, b) => a - b), at = q => s[Math.min(s.length - 1, Math.floor(q * s.length))];
  const avg = gaps.reduce((a, b) => a + b, 0) / gaps.length, r = v => Math.round(v * 10) / 10;
  return { frames: gaps.length, avg_ms: r(avg), fps: r(1000 / avg), p95_ms: r(at(0.95)), worst_ms: r(s[s.length - 1]) };
}
async function row(name, query, { w = 1920, h = 1080, secs = 8 } = {}) {
  await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false });
  const q = 'perf=1' + (/(^|&)auto=/.test(query) ? '' : '&auto=0') + (query ? '&' + query : '');
  await send('Page.navigate', { url: `${BASE}/vista3d?${q}` });
  let ready = false;
  for (let i = 0; i < 240 && !ready; i++) { await sleep(500); try { ready = await ev("!!document.body && document.body.dataset.ready === '1'"); } catch (e) { /* loading */ } }
  if (!ready) { console.log(name.padEnd(28) + ' the page did not become ready'); return { name, query: q, error: 'not ready' }; }
  await sleep(3000);                                                 // shaders compiled, the first shadow drawn
  await ev('(() => { const P = window.__perf; P.gaps = []; P.move = P.draw = P.tags = 0; P.n = 0; })()');
  await sleep(secs * 1000);
  const p = await ev('(() => { const P = window.__perf; return { gaps: P.gaps.slice(1), move: P.move / P.n, draw: P.draw / P.n, tags: P.tags / P.n, calls: P.calls, triangles: P.triangles, gpu: P.gpu, canvas: P.canvas, people: P.people, shadows: P.shadows }; })()');
  const r1 = v => Math.round(v * 100) / 100;
  const out = { name, query: q, ...summary(p.gaps), move_ms: r1(p.move), draw_ms: r1(p.draw), labels_ms: r1(p.tags), calls: p.calls,
    triangles: p.triangles, people: p.people, shadows: p.shadows, canvas: p.canvas, gpu: p.gpu };
  console.log(`${name.padEnd(28)} ${String(out.avg_ms).padStart(6)} ms  ${String(out.fps).padStart(6)} fps   p95 ${String(out.p95_ms).padStart(6)}  worst ${String(out.worst_ms).padStart(7)}   calls ${String(out.calls).padStart(5)}  triangles ${out.triangles}  people ${out.people}`);
  return out;
}

const rows = [];
let failed = false;
try {
  await connect();
  ws.onmessage = e => { const m = JSON.parse(e.data), p = m.id && pending.get(m.id); if (p) { pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); } };
  await send('Page.enable'); await send('Runtime.enable');
  console.log(`server: ${BASE}  set: ${SET}  browser: ${path.basename(exe)}`);
  for (const [name, query, opt] of SETS[SET]) {
    rows.push(await row(name, query, opt));
    fs.writeFileSync(path.join(OUT, `fps3d_${SET}.json`), JSON.stringify({ when: new Date().toISOString(), server: BASE, set: SET, rows }, null, 1));
  }
  const first = rows.find(r => r.gpu);
  console.log('graphics: ' + (first ? first.gpu : 'unknown'));
  if (first && /swiftshader|software|basic render/i.test(first.gpu)) { console.log('This ran in software: the figures say nothing about the graphics chip.'); failed = true; }
  failed = failed || rows.some(r => r.error);
} catch (e) { console.error('fps3d: ' + e.message); failed = true; } finally { try { ws && ws.close(); } catch (e) { /* closed */ } chrome.kill(); }
process.exit(failed ? 1 : 0);
