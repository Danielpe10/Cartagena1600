// Play the seat's screen by hand, in a real browser (docs/view/SEAT_UI_PLAN.md, S1).
//
//     node tools/qa/seat_dock.mjs [http://127.0.0.1:5000] [turns] [out_dir]
//
// Needs a running seat game (python tools/seat_play.py --view 3d --no-browser), Node 22 or later, and the Chrome or
// Edge already on the machine (C16_BROWSER chooses one). Nothing is downloaded. It opens /play3d headless, walks every
// tab and sub-tab, and for each turn chooses the first card of the house's first works, checks it with the scribe,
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
      sheets++;
    }
  }
  const box = await js(`(() => { const a = document.querySelector('#stageWrap').getBoundingClientRect(), d = document.querySelector('#dock').getBoundingClientRect(); return [Math.round(a.bottom), Math.round(d.top), Math.round(a.height)]; })()`);
  if (box[0] > box[1] + 40 || box[2] < 200) fail.push('the dock covers the picture: picture ends at ' + box[0] + ', dock starts at ' + box[1] + ', picture height ' + box[2]);
  await click('#dkBar [data-mode="cartas"]');
  if (!await js(`!!document.querySelector('#dkTo')`)) fail.push('the letters sheet has no writer');
  await shot('cartas');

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
