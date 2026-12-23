// Play the seat's screen by hand, in a real browser (docs/view/SEAT_UI_PLAN.md, S1 and S3).
//
//     node tools/qa/seat_dock.mjs [http://127.0.0.1:5000] [turns] [out_dir]
//
// Needs a running seat game (python tools/seat_play.py --view 3d --no-browser), Node 22 or later, and the Chrome or
// Edge already on the machine (C16_BROWSER chooses one). Nothing is downloaded. It opens /play3d headless, walks every
// tab and sub-tab, checks the places on the map (flags, a click on one, the small plan), and for each turn chooses the first card of the house's first works, checks it with the scribe,
// sends it and waits for the next turn. It fails on a page error, a sheet that draws nothing, a turn that does not
// pass, or a picture the dock covers. It plays the game it is pointed at: use a game you can spare.
import { spawn } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const args = process.argv.slice(2);
const BASE = (args[0] && args[0].startsWith('http') ? args.shift() : 'http://127.0.0.1:5000').replace(/\/$/, '');
const TURNS = Number(args.shift() || 3);
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..');
const OUT = path.resolve(args.shift() || path.join(ROOT, 'logs', 'seat_dock'));
const PORT = 9351;
const exe = [process.env.C16_BROWSER, 'C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/usr/bin/google-chrome', '/usr/bin/chromium'].find(p => p && fs.existsSync(p));
if (!exe) { console.error('No Chrome or Edge found: set C16_BROWSER.'); process.exit(2); }
fs.mkdirSync(OUT, { recursive: true });

const sleep = ms => new Promise(r => setTimeout(r, ms));
const chrome = spawn(exe, ['--headless=new', '--remote-debugging-port=' + PORT, '--user-data-dir=' + path.join(OUT, '_profile'), '--window-size=1600,900',
  '--hide-scrollbars', '--mute-audio', 'about:blank'], { stdio: 'ignore' });
const fail = [];
let ws, seq = 0;
const waiting = new Map();
const send = (method, params = {}) => new Promise((res, rej) => { const id = ++seq; waiting.set(id, { res, rej }); ws.send(JSON.stringify({ id, method, params })); });
const js = async expr => { const r = await send('Runtime.evaluate', { expression: expr, awaitPromise: true, returnByValue: true });
  if (r.exceptionDetails) throw new Error(r.exceptionDetails.exception ? r.exceptionDetails.exception.description : r.exceptionDetails.text); return r.result.value; };
const until = async (expr, secs, what) => { const t0 = Date.now(); for (;;) { const v = await js(expr); if (v) return v; if (Date.now() - t0 > secs * 1000) throw new Error('waited ' + secs + ' s for ' + what); await sleep(300); } };
const click = sel => js(`(() => { const el = document.querySelector(${JSON.stringify(sel)}); if (!el) return false; el.click(); return true; })()`);
const shot = async name => { const r = await send('Page.captureScreenshot', { format: 'png' }); fs.writeFileSync(path.join(OUT, name + '.png'), Buffer.from(r.data, 'base64')); };

try {
  let target;
  for (let i = 0; i < 60 && !target; i++) { try { target = (await (await fetch('http://127.0.0.1:' + PORT + '/json')).json()).find(t => t.type === 'page'); } catch (e) { await sleep(250); } }
  if (!target) throw new Error('the browser did not open');
  ws = new WebSocket(target.webSocketDebuggerUrl);
  await new Promise((res, rej) => { ws.onopen = res; ws.onerror = rej; });
  ws.onmessage = m => { const d = JSON.parse(m.data);
    if (d.id && waiting.has(d.id)) { const w = waiting.get(d.id); waiting.delete(d.id); d.error ? w.rej(new Error(d.error.message)) : w.res(d.result); }
    else if (d.method === 'Runtime.exceptionThrown') fail.push('page error: ' + (d.params.exceptionDetails.exception ? d.params.exceptionDetails.exception.description : d.params.exceptionDetails.text).split('\n')[0]); };
  await send('Runtime.enable'); await send('Page.enable');
  await send('Page.navigate', { url: BASE + '/play3d' });
  await until(`!!document.querySelector('#dkSeal') && !!window.Vista3D`, 90, 'the dock and the city');
  const turn = () => js(`Number((document.querySelector('#dkWho').textContent.match(/vuelta (\\d+)/) || [])[1])`);
  const t0 = await turn();

  // every tab and sub-tab draws something, and the picture keeps its own room over the dock
  const tabs = await js(`[...document.querySelectorAll('#dkBar [data-tab]')].map(b => b.dataset.tab)`);
  if (tabs.join() !== 'persona,casa,gremio,cabildo') fail.push('tabs: ' + tabs.join());
  let sheets = 0;
  for (const t of tabs) {
    await click(`#dkBar [data-tab="${t}"]`);
    if (!await js(`document.querySelector('#dock').classList.contains('open')`)) await click(`#dkBar [data-tab="${t}"]`);
    const subs = await js(`[...document.querySelectorAll('#dkSubs [data-sub]')].map(b => b.dataset.sub)`);
    for (const s of subs) {
      await js(`(() => { const b = [...document.querySelectorAll('#dkSubs [data-sub]')].find(b => b.dataset.sub === ${JSON.stringify(s)}); b.click(); })()`);
      const n = await js(`document.querySelector('#dkSheet').textContent.trim().length`);
      if (n < 10) fail.push('empty sheet: ' + t + ' / ' + s);
      const eng = await js(`(document.querySelector('#dkSheet').textContent.match(/\\b(You are|Your |Children at home|the house's books|change nothing|not possible|cash change|Who you deal)/) || [''])[0]`);   // S4: no sheet prints a line written for the brain
      if (eng) fail.push('a briefing line on the sheet ' + t + ' / ' + s + ': "' + eng + '"');
      if (['familia', 'tratos', 'resumen'].includes(s)) await shot('hoja_' + s);
      sheets++;
    }
  }
  const proj = await js(`fetch('/api/seat/state').then(r => r.json()).then(d => [(d.options || []).length, d.projection ? d.projection.rows.length : -1, !!d.family, (d.record || []).length])`);
  if (proj[0] > 4 && proj[1] < proj[0] - 4) fail.push('the books project ' + (proj[0] - 4) + ' moves and the sheet has ' + proj[1]);
  if (!proj[2]) fail.push('the family sheet has no family');
  const box = await js(`(() => { const a = document.querySelector('#stageWrap').getBoundingClientRect(), d = document.querySelector('#dock').getBoundingClientRect(); return [Math.round(a.bottom), Math.round(d.top), Math.round(a.height)]; })()`);
  if (box[0] > box[1] + 40 || box[2] < 200) fail.push('the dock covers the picture: picture ends at ' + box[0] + ', dock starts at ' + box[1] + ', picture height ' + box[2]);
  await click('#dkBar [data-mode="cartas"]');
  if (!await js(`!!document.querySelector('#dkTo')`)) fail.push('the letters sheet has no writer');
  await shot('cartas');

  // S3, the places on the map: every works on a building of its own, the seat's flagged and named; a sub-tab turns the
  // eye, a click on a flag opens the right sheet, the small plan moves the eye, the switch hides the other houses
  await until(`Number(document.body.dataset.places) > 0`, 40, 'the places on the map');
  const mouse = async (x, y) => { for (const type of ['mouseMoved', 'mousePressed', 'mouseReleased']) await send('Input.dispatchMouseEvent', { type, x, y, button: type === 'mouseMoved' ? 'none' : 'left', buttons: type === 'mousePressed' ? 1 : 0, clickCount: 1 }); };
  const house = await js(`document.querySelector('#dkWho b').textContent`);
  await click('#dkBar [data-tab="casa"]');
  if (!await js(`document.querySelector('#dock').classList.contains('open')`)) await click('#dkBar [data-tab="casa"]');
  const work = await js(`(() => { const b = document.querySelector('#dkSubs .dk-sub.own'); if (!b) return ''; b.click(); return b.dataset.sub.slice(5); })()`);
  await sleep(700);
  const pr = await js(`SeatPlaces.probe()`);
  if (pr.tied !== pr.plots) fail.push('two places share a building: ' + pr.tied + ' places on ' + pr.plots + ' buildings');
  const named = await js(`fetch('/api/spectate/places').then(r => r.json()).then(d => d.houses.reduce((n, h) => n + (h.works.length ? h.works.filter(w => w.plot).length : (h.plot ? 1 : 0)), 0))`);
  if (pr.tied < named) fail.push('the server names a building for ' + named + ' places and only ' + pr.tied + ' stand on one');
  if (work && !pr.mine.some(m => m.name === work && m.screen && m.screen[0] > 0 && m.screen[1] > 0)) fail.push('the eye did not turn to ' + work);
  if (work && (!pr.sel || pr.sel.house !== house)) fail.push('the works of the sub-tab is not the place chosen');
  const names = await js(`[...document.querySelectorAll('#plTags .pl-tag.mine')].filter(e => e.style.display !== 'none').map(e => e.textContent)`);
  if (work && !names.length) fail.push('the seat\'s works has no name on the map');
  await shot('lugares');
  const other = await js(`fetch('/api/spectate/places').then(r => r.json()).then(d => (d.houses.find(h => h.works.length && h.name !== ${JSON.stringify(house)}) || {}).name || '')`);
  if (other) {
    await js(`SeatPlaces.go(${JSON.stringify(other)}) && true`); await sleep(500);
    const at = await js(`SeatPlaces.where(${JSON.stringify(other)})`);
    await js(`SeatPlaces.clear()`);
    if (!at) fail.push('no flag to click for ' + other);
    else { await mouse(at[0], at[1]); await sleep(300);
      const sub = await js(`(document.querySelector('#dkSubs .dk-sub.on') || {}).textContent || ''`);
      if (sub !== other || !/SUS OBRAS/.test(await js(`document.querySelector('#dkSheet').textContent`))) fail.push('a click on the flag of ' + other + ' opened "' + sub + '"');
      await shot('otra_casa'); }
  }
  if (work) {
    await js(`SeatPlaces.go(${JSON.stringify(house)}, ${JSON.stringify(work)}) && true`); await sleep(500);
    const at = await js(`SeatPlaces.where(${JSON.stringify(house)}, ${JSON.stringify(work)})`);
    await js(`SeatPlaces.clear()`); await click('#dkBar [data-tab="persona"]');
    if (at) { await mouse(at[0], at[1]); await sleep(300);
      const sub = await js(`(document.querySelector('#dkSubs .dk-sub.on') || {}).dataset.sub || ''`);
      if (sub !== 'obra:' + work) fail.push('a click on the seat\'s own ' + work + ' opened "' + sub + '"'); }
  }
  const eye0 = await js(`(() => { const t = Vista3D.kit().controls.target; return [t.x, t.z]; })()`);
  const pb = await js(`(() => { const b = document.querySelector('#plPlan canvas').getBoundingClientRect(); return [b.left + b.width * 0.2, b.top + b.height * 0.2, b.width, b.height]; })()`);
  await mouse(pb[0], pb[1]); await sleep(300);
  const eye1 = await js(`(() => { const t = Vista3D.kit().controls.target; return [t.x, t.z]; })()`);
  if (Math.hypot(eye1[0] - eye0[0], eye1[1] - eye0[1]) < 5) fail.push('a click on the small plan did not move the eye');
  await click('#plFoot [data-show="mine"]');
  const only = await js(`SeatPlaces.probe()`);
  if (only.shown !== only.mine.length) fail.push('"mis obras" still shows ' + only.shown + ' places');
  await click('#plFoot [data-show="all"]');
  await js(`SeatPlaces.go(${JSON.stringify(house)}) && true`); await sleep(400);
  await shot('plano');
  await js(`(() => { const t = Vista3D.kit().controls.target; Vista3D.look(t.x - 0.5, t.z - 0.5, 60); })()`); await sleep(400);
  await shot('lugares_lejos');                                       // from far: the flags must still tell the houses apart
  await js(`SeatPlaces.go(${JSON.stringify(house)}) && true`);
  console.log('places: ' + pr.places + ', on a building of their own ' + pr.tied + ', on a staked lot ' + (pr.places - pr.tied) + '; the seat\'s: ' + pr.mine.map(m => m.name).join(', '));

  for (let k = 0; k < TURNS; k++) {
    const was = await turn();
    await click('#dkBar [data-tab="casa"]');
    if (!await js(`document.querySelector('#dock').classList.contains('open')`)) await click('#dkBar [data-tab="casa"]');
    const own = await js(`(() => { const b = document.querySelector('#dkSubs .dk-sub.own'); if (!b) return ''; b.click(); return b.dataset.sub; })()`);
    const picked = own && await js(`(() => { const c = document.querySelector('#dkSheet [data-card]'); if (!c) return ''; c.querySelector('b').click(); return c.querySelector('b').textContent; })()`);
    if (k === 0) await shot('casa_elegida');
    await click('#dkSeal');
    if (picked) { await until(`!!document.querySelector('#dkSheet .dk-card.on, #dkSheet .dk-card.no') || /no responde/.test(document.querySelector('#dkSheet').textContent)`, 30, 'the scribe');
      if (k === 0) await shot('sello'); }
    const word = picked ? await js(`document.querySelector('#dkSheet .dk-card') ? document.querySelector('#dkSheet .dk-card').textContent : ''`) : '';
    await until(`!!document.querySelector('#dkSend') && !document.querySelector('#dkSend').disabled`, 30, 'the send button');
    await click('#dkSend');
    const now = await until(`(() => { const m = document.querySelector('#dkWho') && document.querySelector('#dkWho').textContent.match(/vuelta (\\d+)/); return m && Number(m[1]) > ${was} && !!document.querySelector('#dkSeal') && !document.querySelector('#dkSeal').disabled ? Number(m[1]) : 0; })()`, 240, 'turn ' + (was + 1));
    console.log('turn ' + was + ' -> ' + now + (picked ? '   ' + own + ': ' + picked + '   | ' + word.slice(0, 110) : '   no card on the first works'));
  }
  await shot('fin');
  console.log(sheets + ' sheets drawn; picture ' + box[2] + ' px high over the open panel; turns ' + t0 + ' to ' + await turn());
} catch (e) { fail.push(String(e.message || e)); try { await shot('fallo'); } catch (x) { /* no page */ } }
finally { try { ws && ws.close(); } catch (e) { /* closed */ } chrome.kill(); }
for (const f of fail) console.error('FAIL  ' + f);
console.log(fail.length ? 'FAILED' : 'OK', '  pictures in', OUT);
process.exit(fail.length ? 1 : 0);
