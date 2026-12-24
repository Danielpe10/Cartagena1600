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
  await until(`Number(document.body.dataset.places) > 0`, 90, 'the city drawn, with its places');   // no picture is taken of a town not yet built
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
      if (s.startsWith('obra:')) {                                         // T1: a works shows its flow and its accounts
        const st = await js(`(() => { const e = document.querySelector('#dkSheet'); return { flow: e.querySelectorAll('.dk-flow .dk-fl').length, acc: e.querySelectorAll('.dk-tiles .dk-tile').length >= 3 && !!e.querySelector('.dk-oh .dk-pill'), nan: /NaN|undefined|null/.test(e.textContent) }; })()`);
        if (st.flow < 2 || !st.acc) fail.push('a works without its standing: ' + s);
        if (st.nan) fail.push('a works sheet prints a missing figure: ' + s);
        await shot('hoja_obra');
      }
      if (['familia', 'relaciones', 'resumen'].includes(s)) await shot('hoja_' + s);
      sheets++;
    }
  }
  const proj = await js(`fetch('/api/seat/state').then(r => r.json()).then(d => [(d.options || []).length, d.projection ? d.projection.rows.length : -1, !!d.family, (d.record || []).length])`);
  if (proj[0] > 4 && proj[1] < proj[0] - 4) fail.push('the books project ' + (proj[0] - 4) + ' moves and the sheet has ' + proj[1]);
  if (!proj[2]) fail.push('the family sheet has no family');
  const box = await js(`(() => { const a = document.querySelector('#stageWrap').getBoundingClientRect(), d = document.querySelector('#dock').getBoundingClientRect(); return [Math.round(a.bottom), Math.round(d.top), Math.round(a.height)]; })()`);
  if (box[0] > box[1] + 40 || box[2] < 200) fail.push('the dock covers the picture: picture ends at ' + box[0] + ', dock starts at ' + box[1] + ', picture height ' + box[2]);
  // letters and gifts are in one place, a house's page of Relaciones (Daniel, 2026-12-24): no letters button, no Favores y honra, no loans on Dinero
  if (await js(`!!document.querySelector('#dkBar [data-mode="cartas"]')`)) fail.push('the bar still has a letters button');
  const moved = await js(`fetch('/api/seat/state').then(r => r.json()).then(d => { const t = k => d.tabs.find(x => x.key === k).subs.map(s => s.key); return [t('persona').join(), t('gremio').join(), t('cabildo').includes('abastos'), d.cards.filter(c => c.verb === 'GIFT').map(c => c.tab + '/' + c.sub).join()]; })`);
  if (moved[0] !== 'familia,relaciones,libros' || moved[1] !== 'mio,ciudad' || !moved[2] || (moved[3] && moved[3] !== 'persona/relaciones')) fail.push('the tabs are not as ruled: ' + JSON.stringify(moved));

  // T4, the plaza: every good in a table, the seat's own first; a row pressed opens its chart and its sellers; no buyer is named
  await click('#dkBar [data-mode="plaza"]');
  const pz = await js(`(() => { const e = document.querySelector('#dkSheet'), rows = [...e.querySelectorAll('tr.dk-pzr')]; const mine = rows.find(r => r.classList.contains('mine'));
    if (mine) mine.click(); const d = document.querySelector('#dkSheet tr.dk-pzd');
    return { rows: rows.length, mine: rows.filter(r => r.classList.contains('mine')).length, first: rows[0] ? rows[0].classList.contains('mine') : false, open: !!d, chart: !!(d && d.querySelector('svg')), sellers: d ? d.querySelectorAll('table tr').length : 0,
             nan: /NaN|undefined|null/.test(document.querySelector('#dkSheet').textContent), sparks: document.querySelectorAll('#dkSheet .dk-spark').length }; })()`);
  if (pz.rows < 20) fail.push('the plaza lists ' + pz.rows + ' goods');
  if (!pz.mine || !pz.first) fail.push('the plaza does not put the seat\'s own goods first: ' + JSON.stringify(pz));
  if (!pz.open) fail.push('a good pressed in the plaza did not open');
  if (pz.nan) fail.push('the plaza prints a missing figure');
  await shot('plaza');
  await js(`document.querySelector('#dkSheet [data-pz="falta"]').click()`);
  if (await js(`[...document.querySelectorAll('#dkSheet tr.dk-pzr')].length`) >= pz.rows) fail.push('the plaza\'s filter did not narrow the list');
  await js(`document.querySelector('#dkSheet [data-pz="todos"]').click()`);
  await click('#dkBar [data-mode="parte"]');
  if (!/sellado ninguna vuelta|QUÉ FUE DE TUS ÓRDENES/.test(await js(`document.querySelector('#dkSheet').textContent`))) fail.push('the report sheet is empty');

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
      // a flag of another house opens its page on Relaciones: what there is between the two, and the acts open on it
      const rel = await js(`(() => { const e = document.querySelector('#dkSheet'), on = e.querySelector('.dk-rr.on'); return { sub: (document.querySelector('#dkSubs .dk-sub.on') || {}).dataset.sub || '', who: on ? on.dataset.rel : '',
        head: (e.querySelector('.dk-rh b') || {}).textContent || '', acts: e.querySelectorAll('.dk-act').length, rows: e.querySelectorAll('.dk-rr').length, bad: /NaN|undefined|null/.test(e.textContent) }; })()`);
      if (rel.sub !== 'relaciones' || rel.who !== other || rel.head !== other) fail.push('a click on the flag of ' + other + ' opened ' + JSON.stringify(rel));
      if (rel.acts < 4 || rel.rows < 10) fail.push('the page of ' + other + ' has ' + rel.acts + ' acts and the list ' + rel.rows + ' houses');
      if (rel.bad) fail.push('the page of ' + other + ' prints a missing figure');
      // a few words written from the page are a letter in a person's words, and can be taken back
      await js(`(() => { const i = document.querySelector('#dkSheet [data-rv="say"]'); i.value = 'Saludos; vecino'; i.dispatchEvent(new Event('input', { bubbles: true })); document.querySelector('#dkSheet [data-ract="say"]').click(); })()`);
      const chip = await js(`[...document.querySelectorAll('#dkPicked .dk-chip')].map(c => c.textContent).join('|')`);
      if (!chip.includes('A ' + other + ': «Saludos, vecino»')) fail.push('a letter written on the page reads "' + chip + '"');
      // a gift chosen on the page is the gift card with this house in it
      const gift = await js(`(() => { const b = [...document.querySelectorAll('#dkSheet [data-rord]')].find(b => b.dataset.rord.startsWith('GIFT')); if (!b) return null; b.click(); return [...document.querySelectorAll('#dkPicked .dk-chip')].map(c => c.textContent).join('|'); })()`);
      if (gift !== null && !gift.includes('a ' + other)) fail.push('a gift chosen on the page of ' + other + ' reads "' + gift + '"');
      await shot('relaciones');
      await js(`(() => { for (const x of [...document.querySelectorAll('#dkPicked .dk-chip span')]) { const y = document.querySelector('#dkPicked .dk-chip span'); if (y) y.click(); } })()`);
      if (await js(`document.querySelectorAll('#dkPicked .dk-chip').length`)) fail.push('the letter and the gift could not be taken back'); }
  }
  if (work) {
    await js(`SeatPlaces.go(${JSON.stringify(house)}, ${JSON.stringify(work)}) && true`); await sleep(500);
    const at = await js(`SeatPlaces.where(${JSON.stringify(house)}, ${JSON.stringify(work)})`);
    await js(`SeatPlaces.clear()`); await click('#dkBar [data-tab="gremio"]');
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
    // T2: a works' orders are settings. Move the price slider down ten, as a person would, and read what the sheet says of it.
    const picked = own && await js(`(() => { const r = document.querySelector('#dkSheet [data-mprice]');
      if (!r) { const c = document.querySelector('#dkSheet [data-card]'); if (!c) return ''; c.querySelector('b').click(); return c.querySelector('b').textContent; }
      r.value = -10; r.dispatchEvent(new Event('input', { bubbles: true })); r.dispatchEvent(new Event('change', { bubbles: true }));
      return 'precio ' + document.querySelector('#dkSheet [data-mread]').textContent; })()`);
    if (k === 0 && own) {                                                     // the hands stepper and the input boxes pick and unpick their orders
      const count = () => js(`(document.querySelector('#dkCount') || {}).textContent || ''`);
      const m = await js(`(() => { const q = s => document.querySelector('#dkSheet ' + s); return { slider: !!q('[data-mprice]'), plus: !!q('[data-mhands="1"]'), stock: !!q('[data-m="stock"][data-num]') }; })()`);
      if (!m.slider || !m.plus) fail.push('the works has no settings: ' + JSON.stringify(m));
      if (!/^1 de /.test(await count())) fail.push('the price slider did not count as one order: ' + await count());
      await click('#dkSheet [data-mhands="1"]'); await click('#dkSheet [data-mhands="1"]');
      if (!/^2 de /.test(await count())) fail.push('two more hands did not count as one order: ' + await count());
      if (!/→/.test(await js(`document.querySelector('#dkSheet [data-mhands="1"]').closest('.dk-m').querySelector('.dk-m-r').textContent`))) fail.push('the hands row does not say the change');
      await click('#dkSheet [data-mhands="-1"]'); await click('#dkSheet [data-mhands="-1"]');
      if (!/^1 de /.test(await count())) fail.push('hands put back did not undo the order: ' + await count());
      if (m.stock) {
        await js(`(() => { const i = document.querySelector('#dkSheet [data-m="stock"][data-num]'); i.value = 12; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); })()`);
        if (!/^2 de /.test(await count())) fail.push('an input level did not count as an order: ' + await count());
        await shot('mandos');
        await js(`(() => { const i = document.querySelector('#dkSheet [data-m="stock"][data-num]'); i.value = 0; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); })()`);
        if (!/^1 de /.test(await count())) fail.push('the input level put back did not undo the order: ' + await count());
      }
    }
    if (k === 0) await shot('casa_elegida');
    await click('#dkSeal');
    if (picked) { await until(`!!document.querySelector('#dkSheet .dk-card.on, #dkSheet .dk-card.no') || /no responde/.test(document.querySelector('#dkSheet').textContent)`, 30, 'the scribe');
      if (k === 0) await shot('sello'); }
    const word = picked ? await js(`document.querySelector('#dkSheet .dk-card') ? document.querySelector('#dkSheet .dk-card').textContent : ''`) : '';
    await until(`!!document.querySelector('#dkSend') && !document.querySelector('#dkSend').disabled`, 30, 'the send button');
    await click('#dkSend');
    const now = await until(`(() => { const m = document.querySelector('#dkWho') && document.querySelector('#dkWho').textContent.match(/vuelta (\\d+)/); return m && Number(m[1]) > ${was} && !!document.querySelector('#dkSeal') && !document.querySelector('#dkSeal').disabled ? Number(m[1]) : 0; })()`, 240, 'turn ' + (was + 1));
    // T3: after the seal the turn's report shows first, with each order and what came of it; then the works' sheet carries the strip
    const rep = await js(`(() => { const e = document.querySelector('#dkSheet'); return { on: (document.querySelector('#dkSubs .dk-sub.on') || {}).textContent || '', cards: e.querySelectorAll('.dk-card.on, .dk-card.no').length, text: e.textContent.slice(0, 400), nan: /NaN|undefined|null/.test(e.textContent) }; })()`);
    if (!/parte/i.test(rep.on)) fail.push('after the seal the report did not show first: "' + rep.on + '"');
    if (picked && !rep.cards) fail.push('the report shows no order: ' + rep.text);
    if (rep.nan) fail.push('the report prints a missing figure: ' + rep.text);
    if (k === TURNS - 1) {                                                   // T5: after some turns the works' sheet and Resumen carry their small charts
      await js(`(() => { const b = document.querySelector('#dkSheet [data-tab="casa"][data-to^="obra:"]'); if (b) b.click(); })()`);
      if (own && await js(`document.querySelectorAll('#dkSheet .dk-stand .dk-spark, #dkSheet .dk-flow .dk-spark').length`) < 2) fail.push('the works\' sheet has no small charts after ' + TURNS + ' turns');
      await shot('obra_series');
      await js(`(() => { const b = [...document.querySelectorAll('#dkSubs [data-sub]')].find(b => b.dataset.sub === 'resumen'); if (b) b.click(); })()`);
      if (!await js(`!!document.querySelector('#dkSheet .dk-kv .dk-spark')`)) fail.push('Resumen has no small chart');
      await js(`(() => { const b = [...document.querySelectorAll('#dkSubs [data-sub]')].find(b => b.dataset.sub === 'dinero'); if (b) b.click(); })()`);
      if (!/LO QUE DEBES/.test(await js(`document.querySelector('#dkSheet').textContent`))) fail.push('Dinero has no table of debts');
      await shot('dinero');
      if (await js(`[...document.querySelectorAll('.plan')].some(e => e.offsetParent)`)) fail.push('a rival\'s plan shows on the seat\'s page');
      if (/turno|PoE/.test(await js(`(document.querySelector('#week') || {}).textContent + ' ' + (document.querySelector('#cTre') || {}).textContent`))) fail.push('the top bar still says turno or PoE'); }
    if (k === 0) { await shot('parte');
      await js(`(() => { const b = document.querySelector('#dkSheet [data-tab="casa"][data-to^="obra:"]'); if (b) b.click(); })()`);
      if (picked && !await js(`!!document.querySelector('#dkSheet .dk-strip')`)) fail.push('the works\' sheet has no strip of last turn\'s orders');
      await shot('tira');
      await js(`(() => { const b = [...document.querySelectorAll('#dkSubs [data-sub]')].find(b => b.dataset.sub === 'ordenes'); if (b) b.click(); })()`);
      if (await js(`document.querySelectorAll('#dkSheet table tr').length`) < 2) fail.push('the book of orders is empty after a turn');
      await shot('ordenes'); }
    console.log('turn ' + was + ' -> ' + now + (picked ? '   ' + own + ': ' + picked + '   | ' + word.slice(0, 110) : '   no card on the first works'));
  }

  // S5, the keys: 1 to 4 the tabs, Enter the scribe's sheet, Esc back; none of them while a field has the keyboard
  const key = async (k, code, vk) => { for (const type of ['keyDown', 'keyUp']) await send('Input.dispatchKeyEvent', { type, key: k, code, windowsVirtualKeyCode: vk, text: type === 'keyDown' && k.length === 1 ? k : undefined }); await sleep(250); };
  const onTab = () => js(`(document.querySelector('#dkBar .dk-tab.on') || {dataset: {}}).dataset.tab || (document.querySelector('#dkSubs .dk-sub.on') || {}).textContent || ''`);
  await js(`document.activeElement && document.activeElement.blur()`);
  await key('4', 'Digit4', 52); if (await onTab() !== 'cabildo') fail.push('the key 4 did not open CABILDO: ' + await onTab());
  await key('2', 'Digit2', 50); if (await onTab() !== 'casa') fail.push('the key 2 did not open CASA: ' + await onTab());
  await key('Enter', 'Enter', 13); if (await onTab() !== 'El sello') fail.push('Enter did not open the scribe\'s sheet: ' + await onTab());
  await key('Escape', 'Escape', 27); if (await onTab() !== 'casa') fail.push('Esc did not leave the scribe\'s sheet: ' + await onTab());
  // a key held down is one press: Enter with its repeats opens the scribe's sheet and does not send the turn (c16-qa, 2026-12-23)
  const tHeld = await turn();
  await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 });
  for (let i = 0; i < 40; i++) { await send('Input.dispatchKeyEvent', { type: 'keyDown', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13, autoRepeat: true }); await sleep(33); }
  await send('Input.dispatchKeyEvent', { type: 'keyUp', key: 'Enter', code: 'Enter', windowsVirtualKeyCode: 13 }); await sleep(1500);
  if (await turn() !== tHeld || await onTab() !== 'El sello' || await js(`/pasa|decide/i.test(document.querySelector('#dkCount').textContent)`)) fail.push('Enter held down passed the turn');
  await key('Escape', 'Escape', 27);
  const tBefore = await turn();
  await key('1', 'Digit1', 49); await click('#dkSubs [data-sub="relaciones"]'); await js(`document.querySelector('[data-rv="say"]').focus()`);
  await key('4', 'Digit4', 52);                                                              // in a field, 4 is a figure and not the fourth tab
  if (await js(`document.querySelector('[data-rv="say"]').value`) !== '4' || await onTab() !== 'persona' || await turn() !== tBefore) fail.push('a key typed in a letter moved the screen');
  await js(`(() => { const v = document.querySelector('[data-rv="say"]'); v.value = ''; v.dispatchEvent(new Event('input', { bubbles: true })); document.activeElement.blur(); })()`);

  // S5, the room opened in place: the inside of the works in a frame over the picture, the page not left, the dock still there
  await key('2', 'Digit2', 50);
  await js(`(() => { const b = document.querySelector('#dkSubs .dk-sub.own'); if (b) b.click(); })()`);
  if (await click('#dkSheet [data-inside]')) {
    await until(`(() => { const f = document.querySelector('#dkRoom iframe'); return !!f && f.contentDocument && f.contentDocument.body && f.contentDocument.body.dataset.ready === '1'; })()`, 60, 'the room in its frame');
    await sleep(800); await shot('cuarto');
    if (!await js(`location.pathname === '/play3d' && !!document.querySelector('#dkSeal')`)) fail.push('the room took the page');
    if (await js(`!!document.querySelector('#dkRoom iframe').contentDocument.querySelector('a.back')`)) fail.push('the framed room has a way back of its own');
    await js(`document.querySelector('#dkRoom iframe').contentWindow.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' }))`); await sleep(300);
    if (await js(`!!document.querySelector('#dkRoom')`)) fail.push('Esc inside the room did not close it');
  } else fail.push('the works\' sheet has no way inside');
  await click('#dkBar [data-tab="cabildo"]'); if (!await js(`document.querySelector('#dock').classList.contains('open')`)) await click('#dkBar [data-tab="cabildo"]');
  await js(`(() => { const b = [...document.querySelectorAll('#dkSubs [data-sub]')].find(b => b.dataset.sub === 'cabildo'); if (b) b.click(); })()`);
  if (await click('#dkSheet [data-hall]')) { await until(`!!document.querySelector('#dkRoom iframe')`, 10, 'the hall in its frame'); await click('#dkRoomX'); if (await js(`!!document.querySelector('#dkRoom')`)) fail.push('the hall did not close'); }

  // S5, the two sizes of screen: at each the bar's seal is whole on the page, the picture keeps its room, no sheet spills sideways
  for (const [w, h] of [[1366, 768], [1920, 1080]]) {
    await send('Emulation.setDeviceMetricsOverride', { width: w, height: h, deviceScaleFactor: 1, mobile: false }); await sleep(900);
    for (const [t, sub] of [['casa', ''], ['persona', 'familia'], ['persona', 'relaciones'], ['cabildo', 'cabildo']]) {
      await key(String(['persona', 'casa', 'gremio', 'cabildo'].indexOf(t) + 1), 'Digit', 49);
      if (!await js(`document.querySelector('#dock').classList.contains('open')`)) await click(`#dkBar [data-tab="${t}"]`);
      if (sub) await js(`(() => { const b = [...document.querySelectorAll('#dkSubs [data-sub]')].find(b => b.dataset.sub === ${JSON.stringify(sub)}); if (b) b.click(); })()`);
      else await js(`(() => { const b = document.querySelector('#dkSubs .dk-sub.own'); if (b) b.click(); })()`);
      await sleep(250);
      const m = await js(`(() => { const s = document.querySelector('#dkSeal').getBoundingClientRect(), a = document.querySelector('#stageWrap').getBoundingClientRect(), sh = document.querySelector('#dkSheet'), c = document.querySelector('#dkCount').getBoundingClientRect(),
        tabs = [...document.querySelectorAll('#dkBar [data-tab]')].map(b => b.getBoundingClientRect()); return { seal: Math.round(s.right), w: innerWidth, pic: Math.round(a.height), spill: sh.scrollWidth - sh.clientWidth, tabs: tabs.every(r => r.width > 40 && r.left >= 0), over: Math.round(tabs[3].right - document.querySelector('#dkWho').getBoundingClientRect().left), count: Math.round(c.width) }; })()`);
      if (m.seal > m.w || m.seal < m.w - 60) fail.push(w + 'x' + h + ' ' + t + ': the seal is not whole at the bar\'s end (' + m.seal + ' of ' + m.w + ')');
      if (m.pic < 200) fail.push(w + 'x' + h + ' ' + t + ': the picture is ' + m.pic + ' px high');
      if (m.spill > 2) fail.push(w + 'x' + h + ' ' + t + '/' + sub + ': the sheet spills ' + m.spill + ' px sideways');
      if (!m.tabs || m.over > 0) fail.push(w + 'x' + h + ' ' + t + ': the tabs are squeezed or covered');
      await shot('talla_' + w + '_' + t + (sub ? '_' + sub : ''));
    }
    await click('#dkBar [data-mode="plaza"]'); await sleep(250);
    if (!await js(`!!document.querySelector('#dkSheet table.dk-pz')`)) await click('#dkBar [data-mode="plaza"]');
    const sp = await js(`(() => { const sh = document.querySelector('#dkSheet'), r = sh.querySelector('tr.dk-pzr.mine'); if (r && !sh.querySelector('tr.dk-pzd')) r.click(); return sh.scrollWidth - sh.clientWidth; })()`);
    if (sp > 2) fail.push(w + 'x' + h + ' plaza: the sheet spills ' + sp + ' px sideways');
    await shot('talla_' + w + '_plaza');
    await key('Escape', 'Escape', 27);
  }
  await send('Emulation.clearDeviceMetricsOverride');

  // S2, two works of one name (finding 7): the page is read again with the seat's first works doubled in what the server says;
  // they share a sub-tab, the sheet shows each on its own with its own way to the map, and the map names them first and second
  await send('Page.addScriptToEvaluateOnNewDocument', { source: `(() => { const f = window.fetch; window.fetch = async (u, o) => { const r = await f(u, o), url = String(u);
    if (!/\\/api\\/(seat\\/state|spectate\\/places)$/.test(url.split('?')[0]) || !r.ok) return r;
    const d = await r.clone().json();
    if (d.casa && d.casa.buildings && d.casa.buildings[0]) d.casa.buildings.push(Object.assign({}, d.casa.buildings[0], { workers: 1 }));
    if (d.houses && d.house === undefined) { const me = d.houses.find(h => h.name === window.__seat); if (me && me.works[0]) me.works.push(Object.assign({}, me.works[0], { n: me.works.length, at: [me.works[0].at[0] + 9, me.works[0].at[1] + 9], plot: null })); }
    if (d.house) window.__seat = d.house;
    return new Response(JSON.stringify(d), { status: 200, headers: { 'Content-Type': 'application/json' } }); }; })()` });
  await send('Page.navigate', { url: BASE + '/play3d?tab=casa' });
  await until(`!!document.querySelector('#dkSeal') && !!window.Vista3D && Number(document.body.dataset.places) > 0`, 90, 'the page with a doubled works');
  await js(`SeatPlaces.load(window.__seat)`); await sleep(600);
  const twin = await js(`(() => { const b = document.querySelector('#dkSubs .dk-sub.own'); b.click(); const sh = document.querySelector('#dkSheet');
    return { tab: b.textContent, heads: [...sh.querySelectorAll('h3')].map(h => h.textContent), ways: [...sh.querySelectorAll('[data-see][data-n]')].map(x => x.dataset.n), note: /una orden los nombra a todos/.test(sh.textContent),
             mine: SeatPlaces.probe().mine.length, subs: document.querySelectorAll('#dkSubs .dk-sub.own').length }; })()`);
  if (!/×2/.test(twin.tab) || twin.subs !== 1) fail.push('two works of one name: the sub-tab is ' + twin.tab + ', ' + twin.subs + ' sub-tabs');
  if (twin.ways.join() !== '0,1' || !twin.note || twin.heads.filter(h => / [12]$/.test(h)).length !== 2) fail.push('two works of one name: the sheet shows ' + JSON.stringify(twin));
  if (twin.mine !== 2) fail.push('two works of one name: the map has ' + twin.mine + ' of the seat\'s places');
  await js(`document.querySelectorAll('#dkSheet [data-see][data-n]')[1].click()`); await sleep(700);
  const tags = await js(`[...document.querySelectorAll('#plTags .pl-tag.mine')].map(e => e.textContent)`);
  if (!tags.some(t => / 1$/.test(t)) || !tags.some(t => / 2$/.test(t))) fail.push('two works of one name: the map names them ' + tags.join(' | '));
  if (await js(`(SeatPlaces.probe().sel || {}).n`) !== 1) fail.push('two works of one name: "ver en el mapa" of the second did not choose the second');
  await shot('dos_obras');
  await shot('fin');
  console.log(sheets + ' sheets drawn; picture ' + box[2] + ' px high over the open panel; turns ' + t0 + ' to ' + await turn());
} catch (e) { fail.push(String(e.message || e)); try { await shot('fallo'); } catch (x) { /* no page */ } }
finally { try { ws && ws.close(); } catch (e) { /* closed */ } chrome.kill(); }
for (const f of fail) console.error('FAIL  ' + f);
console.log(fail.length ? 'FAILED' : 'OK', '  pictures in', OUT);
process.exit(fail.length ? 1 : 0);
