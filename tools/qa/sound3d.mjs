// Watch the 3D view's sound for a long time and record whether it holds up (docs/view/VISTA_PLAN.md, A6 and gate 8).
//
//     node tools/qa/sound3d.mjs [http://127.0.0.1:5000] [minutes] [out_dir] [--visible] [--hear] [--query a=1&b=2]
//
// Needs a running server that plays turns for that long (python play_server.py --spectate --no-browser --map
// cartagena_real --turns 600), Node 22 or later, and the Chrome or Edge already on the machine (C16_BROWSER chooses
// one). Nothing is downloaded. The browser runs headless unless --visible; it is muted unless --hear (the sound is
// made and scheduled all the same, only not sent to the speakers). It opens /vista3d over the harbour with a ship
// coming in (ship=1) and the sound map on, clicks once so the sound may start, and lets the turns run.
//
// From the second third to the half of the run the page's tab is put behind another, as a streamer's would be.
// Every five seconds it reads the page: the ambience's and the music's audio clocks against the wall clock, what the
// sound is told (nearness and side of the harbour, the market and the saluting ship), the salute counters, the short
// sounds as they are scheduled, the page's memory and frame rate, and page errors. A picture is taken a few seconds
// after each of the first three salutes. Writes sound3d.jsonl (one line a sample), sound3d_sounds.json (every short
// sound with its place and side), sound3d_summary.json and the pictures into out_dir (default logs/vista3d_sound).
//
// What the summary checks: every salute asked was fired; three guns each from a ship that was still there; no two
// salutes closer than the ambience's own limit (150 s); no short sound starting inside a salute; one sound at a
// time; no sound over a song (static/ambience.js waits for the music's rests); the two audio
// clocks within a second of the wall clock over the run (the music's clock fell 8 minutes behind in an hour once,
// docs/view/VISTA_PLAN.md C4); no page errors; the page's memory not climbing without end.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const flag = f => { const i = args.indexOf(f); if (i < 0) return false; args.splice(i, 1); return true; };
const opt = f => { const i = args.indexOf(f); if (i < 0) return null; const v = args[i + 1]; args.splice(i, 2); return v; };
const VISIBLE = flag('--visible'), HEAR = flag('--hear'), EXTRA = opt('--query');
const BASE = (args[0] && args[0].startsWith('http') ? args.shift() : 'http://127.0.0.1:5000').replace(/\/$/, '');
const MINUTES = parseFloat(args.shift() || '60');
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.resolve(args.shift() || path.join(ROOT, 'logs', 'vista3d_sound'));
const PORT = 9348;
const QUERY = 'at=180,290,34&ship=1&sounds=1&speed=12' + (EXTRA ? '&' + EXTRA : '');
const SALUTE_GAP = 150, SALUTE_LEN = 3 * 2.6 + 2;                   // static/ambience.js: one salute every 2.5 minutes at most; three guns 2.6 s apart and their echo

const exe = [process.env.C16_BROWSER, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium',
  '/usr/bin/chromium-browser'].find(p => p && fs.existsSync(p));
if (!exe) { console.error("No Chrome or Edge found: set C16_BROWSER to the browser's path."); process.exit(2); }
fs.mkdirSync(OUT, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = spawn(exe, [...(VISIBLE ? [] : ['--headless=new']), `--remote-debugging-port=${PORT}`,
  `--user-data-dir=${path.join(OUT, '_profile')}`, '--no-first-run', '--no-default-browser-check',
  '--autoplay-policy=no-user-gesture-required', ...(HEAR ? [] : ['--mute-audio']), '--window-size=1920,1080',
  '--use-angle=d3d11', '--enable-gpu', '--ignore-gpu-blocklist', 'about:blank'], { stdio: 'ignore' });

let ws, id = 0;
const pending = new Map(), errors = [];
function send(method, params = {}, sessionId) {
  return new Promise((res, rej) => { const i = ++id; pending.set(i, { res, rej }); ws.send(JSON.stringify({ id: i, method, params, ...(sessionId ? { sessionId } : {}) })); });
}
let SESSION = null;
async function ev(expression) {
  const r = await send('Runtime.evaluate', { expression, returnByValue: true, awaitPromise: true }, SESSION);
  if (r.exceptionDetails) throw new Error('page: ' + JSON.stringify(r.exceptionDetails).slice(0, 200));
  return r.result.value;
}
async function connect() {
  for (let i = 0; i < 40; i++) {
    try {
      const v = await (await fetch(`http://127.0.0.1:${PORT}/json/version`)).json();
      ws = new WebSocket(v.webSocketDebuggerUrl); await new Promise((r, j) => { ws.onopen = r; ws.onerror = j; }); return;
    } catch (e) { /* the browser is still starting */ }
    await sleep(500);
  }
  throw new Error('the browser did not answer on port ' + PORT);
}

const SAMPLE = `(async () => {
  const n0 = performance.now(); let n = 0;
  await new Promise(done => { const tick = () => { n++; if (performance.now() - n0 < 1000) requestAnimationFrame(tick); else done(); }; requestAnimationFrame(tick); setTimeout(done, 1500); });
  const S = window.__sound || {}, A = window.Ambience && Ambience.look ? Ambience.look() : null;
  return { wall: Date.now(), page: performance.now(), visible: document.visibilityState, fps: n / ((performance.now() - n0) / 1000),
    heap: performance.memory ? performance.memory.usedJSHeapSize : null, amb_state: window.Ambience ? Ambience.state() : null,
    amb: A, music: window.Music && Music.debug ? Music.debug() : null, near: S.near || null, salute: S.salute || null,
    log: (S.log || []).slice(-80), songs: (window.__songs || []).slice(-6), turn: document.body.dataset.turn || null, boats: window.__boats ? { under_way: window.__boats.under_way, land: window.__boats.land, touch: window.__boats.touch } : null };
})()`;

const samples = [], sounds = new Map(), shots = [], songs = [];   // songs: [start, end] on the wall clock
let failed = false;
try {
  await connect();
  ws.onmessage = e => {
    const m = JSON.parse(e.data), p = m.id && pending.get(m.id);
    if (p) { pending.delete(m.id); m.error ? p.rej(new Error(m.error.message)) : p.res(m.result); return; }
    if (m.method === 'Runtime.exceptionThrown') errors.push({ at: Date.now(), text: JSON.stringify(m.params.exceptionDetails).slice(0, 300) });
    if (m.method === 'Runtime.consoleAPICalled' && m.params.type === 'error') errors.push({ at: Date.now(), text: m.params.args.map(a => a.value || a.description || '').join(' ').slice(0, 300) });
  };
  const { targetId } = await send('Target.createTarget', { url: 'about:blank' });
  SESSION = (await send('Target.attachToTarget', { targetId, flatten: true })).sessionId;
  await send('Page.enable', {}, SESSION); await send('Runtime.enable', {}, SESSION);
  await send('Emulation.setDeviceMetricsOverride', { width: 1920, height: 1080, deviceScaleFactor: 1, mobile: false }, SESSION);
  await send('Page.navigate', { url: `${BASE}/vista3d?${QUERY}` }, SESSION);
  let ready = false;
  for (let i = 0; i < 240 && !ready; i++) { await sleep(500); try { ready = await ev("!!document.body && document.body.dataset.ready === '1'"); } catch (e) { /* loading */ } }
  if (!ready) throw new Error('the page did not become ready');
  // The songs' windows, as the ambience reads them (Music.window: when the song now on the audio clock starts and ends), on the page's clock.
  await ev(`(() => { window.__songs = []; setInterval(() => { const w = window.Music && Music.window && Music.window(); if (!w || !isFinite(w.end)) return; const p = performance.now(), s = Math.round(p + w.start * 1000), e = Math.round(p + w.end * 1000), L = window.__songs, last = L[L.length - 1]; if (!last || Math.abs(last[0] - s) > 3000) L.push([s, e]); else last[1] = e; }, 500); return 1; })()`);
  for (const type of ['mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x: 760, y: 1000, button: 'left', clickCount: 1 }, SESSION);   // the click a browser wants before it plays sound
  console.log(`server: ${BASE}  ${MINUTES} min  ${VISIBLE ? 'visible' : 'headless'}${HEAR ? ', heard' : ', muted'}  browser: ${path.basename(exe)}  out: ${OUT}`);
  const t0 = Date.now(), end = t0 + MINUTES * 60000, behindFrom = t0 + MINUTES * 60000 / 3, behindTo = t0 + MINUTES * 60000 / 2;
  let other = null, lastPrint = 0;
  const log = fs.createWriteStream(path.join(OUT, 'sound3d.jsonl'));
  while (Date.now() < end) {
    const now = Date.now();
    if (!other && now >= behindFrom && now < behindTo) { other = (await send('Target.createTarget', { url: 'about:blank' })).targetId; await send('Target.activateTarget', { targetId: other }); console.log('tab put behind another'); }
    if (other && now >= behindTo) { await send('Target.activateTarget', { targetId }); await send('Target.closeTarget', { targetId: other }); other = null; console.log('tab brought back'); }
    let s;
    try { s = await ev(SAMPLE); } catch (e) { errors.push({ at: now, text: 'sample: ' + e.message }); await sleep(5000); continue; }
    for (const [a, b] of s.songs) { const w = [s.wall - (s.page - a), s.wall - (s.page - b)], same = songs.find(x => Math.abs(x[0] - w[0]) < 3000); if (same) same[1] = w[1]; else songs.push(w); }
    for (const l of s.log) { const k = l[0] + '@' + l[1]; if (!sounds.has(k)) sounds.set(k, { kind: l[0], at_ms: l[1], len_ms: l[2], place: l[3], side: l[4], wall: s.wall - (s.page - l[1]) }); }
    const row = { min: +((now - t0) / 60000).toFixed(2), wall: s.wall, visible: s.visible, fps: +s.fps.toFixed(1), heap_mb: s.heap && +(s.heap / 1048576).toFixed(1),
      amb_state: s.amb_state, amb_t: s.amb && s.amb.t, music_t: s.music && +s.music.t.toFixed(2), music_state: s.music && s.music.state, song: s.music && s.music.song,
      near: s.near && Object.fromEntries(Object.entries(s.near).map(([k, v]) => [k, v === null ? null : +v.toFixed(2)])), salute: s.salute, salute_wait: s.amb && s.amb.salute, boats: s.boats };
    samples.push(row); log.write(JSON.stringify(row) + '\n');
    const fresh = [...sounds.values()].filter(x => x.kind === 'salute' && !x.shot && x.wall + 4500 < now);
    for (const x of fresh) { x.shot = true; if (shots.length < 3) { const f = `sound3d_salute_${shots.length + 1}.jpg`; const p = await send('Page.captureScreenshot', { format: 'jpeg', quality: 85 }, SESSION); fs.writeFileSync(path.join(OUT, f), Buffer.from(p.data, 'base64')); shots.push(f); } }
    if (now - lastPrint > 60000) { lastPrint = now; console.log(`${row.min.toFixed(1).padStart(5)} min  ${row.visible.padEnd(7)} fps ${String(row.fps).padStart(5)}  heap ${row.heap_mb} MB  sound ${row.amb_state}  salutes ${JSON.stringify(row.salute)}  short sounds ${sounds.size}  errors ${errors.length}`); }
    await sleep(Math.max(0, 5000 - (Date.now() - now)));
  }
  log.end();
} catch (e) { console.error('sound3d: ' + e.message); errors.push({ at: Date.now(), text: e.message }); failed = true; }
finally { try { ws && ws.close(); } catch (e) { /* closed */ } chrome.kill(); }

// The summary: what held and what did not.
const list = [...sounds.values()].sort((a, b) => a.at_ms - b.at_ms).map(({ shot, ...x }) => x);
fs.writeFileSync(path.join(OUT, 'sound3d_sounds.json'), JSON.stringify(list, null, 1));
const salutes = list.filter(x => x.kind === 'salute'), short = list.filter(x => x.kind !== 'salute');
const gaps = salutes.slice(1).map((x, i) => (x.at_ms - salutes[i].at_ms) / 1000);
const inside = short.filter(x => salutes.some(s => x.at_ms > s.at_ms && x.at_ms < s.at_ms + SALUTE_LEN * 1000));
let overlaps = 0, minGap = Infinity;                                 // one sound at a time: each starts after the one before has ended
for (let i = 1; i < list.length; i++) { const g = list[i].at_ms - (list[i - 1].at_ms + list[i - 1].len_ms); minGap = Math.min(minGap, g); if (g < 0) overlaps++; }
const overSong = list.filter(x => songs.some(([a, b]) => x.wall < b && x.wall + x.len_ms > a)).map(x => ({ kind: x.kind, wall: x.wall }));
const clock = key => {                                                // how far an audio clock moved against the wall clock, first sample to last
  const r = samples.filter(x => typeof x[key] === 'number'); if (r.length < 2) return null;
  const a = r[0], b = r[r.length - 1];
  return { over_min: +((b.wall - a.wall) / 60000).toFixed(1), behind_s: +(((b.wall - a.wall) / 1000) - (b[key] - a[key])).toFixed(2) };
};
const heaps = samples.map(x => x.heap_mb).filter(Number.isFinite), last = samples[samples.length - 1] || {};
const third = Math.max(1, Math.floor(heaps.length / 3)), mean = a => a.reduce((p, q) => p + q, 0) / (a.length || 1);
const byKind = {}; for (const x of list) byKind[x.kind] = (byKind[x.kind] || 0) + 1;
const sum = {
  when: new Date().toISOString(), server: BASE, query: QUERY, minutes: MINUTES, browser: path.basename(exe), visible: VISIBLE, heard: HEAR,
  samples: samples.length, behind_samples: samples.filter(x => x.visible !== 'visible').length,
  sounds_by_kind: byKind, salute_counters: last.salute || null,
  salutes: salutes.map(x => ({ min: +((x.wall - (samples[0] || {}).wall) / 60000).toFixed(2), place: x.place, side: x.side })),
  salute_gaps_s: gaps.map(g => +g.toFixed(1)),
  checks: {
    every_salute_asked_was_fired: last.salute ? last.salute.asked === last.salute.fired + (last.salute.seen || 0) + (last.salute.withdrawn || 0) : null,   // seen: fired with no sound to hear it; withdrawn: she turned to go out first
    three_guns_each: last.salute ? last.salute.guns === 3 * (salutes.filter(x => x.place === 'ship').length + (last.salute.seen || 0)) : null,
    salutes_kept_apart: gaps.every(g => g >= SALUTE_GAP - 1),
    nothing_over_a_salute: inside.length === 0,
    one_sound_at_a_time: overlaps === 0, min_gap_between_sounds_s: Number.isFinite(minGap) ? +(minGap / 1000).toFixed(1) : null,
    songs_seen: songs.length, no_sound_over_a_song: overSong.length === 0,
    ambience_clock: clock('amb_t'), music_clock: clock('music_t'),
    clocks_within_a_second: ['amb_t', 'music_t'].every(k => { const c = clock(k); return !c || Math.abs(c.behind_s) <= 1; }),
    heap_mb_first_third: +mean(heaps.slice(0, third)).toFixed(1), heap_mb_last_third: +mean(heaps.slice(-third)).toFixed(1),
    no_page_errors: errors.length === 0,
  },
  short_sounds_over_a_salute: inside, sounds_over_a_song: overSong, songs: songs.map(([a, b]) => ({ min: +((a - ((samples[0] || {}).wall || a)) / 60000).toFixed(2), secs: +((b - a) / 1000).toFixed(0) })), errors: errors.slice(0, 20), pictures: shots,
};
fs.writeFileSync(path.join(OUT, 'sound3d_summary.json'), JSON.stringify(sum, null, 1));
console.log(JSON.stringify(sum.checks, null, 1));
console.log('sounds: ' + JSON.stringify(byKind) + '   salutes at: ' + sum.salutes.map(s => s.min + ' min (' + s.place + ', side ' + s.side + ')').join(', '));
process.exit(failed ? 1 : 0);
