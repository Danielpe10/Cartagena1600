/* seat.js -- the desk of the person's house, over the spectator view (tools/seat_play.py serves it at /play)
   or over the 3D view (at /play3d; docs/view/VISTA_PLAN.md F).
   On /play it is loaded after spectate.html's own script: it uses that page's step(), and keeps the city
   paused until the person seals the turn. On /play3d the page is a module that holds the turn itself and
   gives the desk window.Vista3D: its step(), and followHouse() so the eye keeps to the seat's own head. */
(function () {
  'use strict';
  const IS3D = location.pathname.replace(/\/+$/, '') === '/play3d';
  if (!IS3D) paused = true;                        // the turn belongs to the desk
  const vista = () => new Promise(res => {         // the 3D page's module runs after this script: wait for it
    const t0 = Date.now(), look = () => window.Vista3D ? res(window.Vista3D) : Date.now() - t0 > 60000 ? res(null) : setTimeout(look, 200);
    look();
  });
  const step3 = async () => { const v = await vista(); if (v) await v.step(); };
  const turn = () => IS3D ? step3() : step();      // the page's own turn
  let followed = false;

  const css = `
  #deskBtn { position: fixed; left: 18px; bottom: 54px; z-index: 50; background: #2a1c12; color: #f2c14e; border: 2px solid #f2c14e;
             border-radius: 8px; padding: 10px 16px; font: 700 15px Georgia, serif; cursor: pointer; box-shadow: 0 4px 14px #000a; }
  #desk { position: fixed; inset: 0; z-index: 60; background: #0009; display: none; align-items: center; justify-content: center; }
  #desk.open { display: flex; }
  #deskBox { width: min(1080px, 94vw); max-height: 92vh; overflow: auto; background: #f1e3c4; color: #2a1c12; border-radius: 10px;
             border: 3px solid #6b4a24; box-shadow: 0 10px 40px #000c; font: 15px Georgia, serif; padding: 18px 22px 20px; }
  #deskBox h2 { margin: 0; font-size: 22px; } #deskBox h3 { margin: 16px 0 8px; font-size: 13px; letter-spacing: 1.5px; color: #6b4a24; }
  #deskHead { display: flex; align-items: baseline; gap: 14px; border-bottom: 2px solid #6b4a24; padding-bottom: 8px; }
  #deskHead .sub { color: #6b4a24; font-size: 14px; } #deskHead .x { margin-left: auto; cursor: pointer; font-size: 14px; color: #6b4a24; }
  .dk-row { display: grid; grid-template-columns: repeat(auto-fill, minmax(238px, 1fr)); gap: 10px; }
  .dk-card { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 10px 12px; }
  .dk-card.pick { cursor: pointer; } .dk-card.pick:hover { border-color: #6b4a24; }
  .dk-card.on { border-color: #1f6b3a; background: #e3f1dc; box-shadow: inset 0 0 0 1px #1f6b3a; }
  .dk-card.no { border-color: #a12a2a; background: #f6dcd6; }
  .dk-card b { display: block; font-size: 15px; } .dk-card small { display: block; color: #5b4a33; font-size: 12px; margin-top: 4px; line-height: 1.35; }
  .dk-card input, .dk-card select, #deskBox input, #deskBox select { font: 14px Georgia, serif; padding: 3px 5px; border: 1px solid #a58c5f;
             border-radius: 4px; background: #fffaf0; color: #2a1c12; }
  .dk-card input[type=number], .dk-ord input[type=number] { width: 78px; }
  .dk-grp { margin: 4px 0 12px; } .dk-grp h4 { margin: 10px 0 6px; font-size: 12px; letter-spacing: 1.5px; color: #8a6a3a; font-weight: 700; border-bottom: 1px dotted #c9b48a; padding-bottom: 3px; }
  .dk-ords { display: grid; grid-template-columns: repeat(auto-fill, minmax(300px, 1fr)); gap: 10px; }
  .dk-ord { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 9px 12px 10px; cursor: pointer; display: flex; flex-direction: column; gap: 5px; }
  .dk-ord:hover { border-color: #6b4a24; }
  .dk-ord.on { border-color: #1f6b3a; background: #e3f1dc; box-shadow: inset 0 0 0 1px #1f6b3a; }
  .dk-ord-h { display: flex; align-items: baseline; gap: 8px; } .dk-ord-h b { font-size: 15px; flex: 1; }
  .dk-tick { font-size: 12px; color: #8a6a3a; white-space: nowrap; } .dk-ord.on .dk-tick { color: #1f6b3a; font-weight: 700; }
  .dk-what { font-size: 13px; color: #3a2a1a; line-height: 1.35; }
  .dk-set { font-size: 14px; display: flex; flex-wrap: wrap; align-items: center; gap: 6px; }
  .dk-set select { max-width: 100%; } .dk-prev { color: #1f6b3a; font-size: 13px; }
  .dk-facts { font-size: 12px; color: #6b5a40; line-height: 1.4; } .dk-risk { font-size: 12px; color: #a12a2a; line-height: 1.4; }
  #dkPicked { margin: -2px 0 4px; }
  .dk-btn { background: #6b4a24; color: #fbf3df; border: 0; border-radius: 6px; padding: 6px 12px; font: 700 13px Georgia, serif; cursor: pointer; margin: 6px 6px 0 0; }
  .dk-btn.alt { background: #fbf3df; color: #6b4a24; border: 1px solid #6b4a24; } .dk-btn.on { background: #1f6b3a; color: #fff; border-color: #1f6b3a; }
  .dk-btn.bad.on { background: #a12a2a; border-color: #a12a2a; }
  .dk-btn.big { font-size: 16px; padding: 10px 20px; } .dk-btn:disabled { opacity: .5; cursor: default; }
  .dk-line { margin: 2px 0; font-size: 14px; } .dk-dim { color: #6b5a40; font-size: 13px; }
  .dk-chip { display: inline-block; background: #e3f1dc; border: 1px solid #1f6b3a; border-radius: 12px; padding: 2px 10px; margin: 3px 6px 0 0; font-size: 13px; }
  .dk-chip span { cursor: pointer; margin-left: 6px; color: #a12a2a; }
  #deskFoot { display: flex; align-items: center; gap: 14px; margin-top: 16px; border-top: 2px solid #6b4a24; padding-top: 12px; }
  #deskCount { color: #6b4a24; font-size: 14px; } #deskSteward { margin-top: 10px; }
  #deskBox table { border-collapse: collapse; width: 100%; font-size: 13px; } #deskBox td, #deskBox th { text-align: left; padding: 3px 8px; border-bottom: 1px solid #d9c7a0; }
  #deskBox tr.me td { font-weight: 700; } #deskBox tr.rival td { color: #a12a2a; }
  #deskBox pre { font: 12px Consolas, monospace; background: #fbf3df; border: 1px solid #c9b48a; padding: 8px; overflow: auto; margin: 0; }
  .dk-led { display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin: 10px 0 4px; }
  .dk-led > div { background: #fbf3df; border: 2px solid #c9b48a; border-radius: 8px; padding: 8px 12px; }
  .dk-led > div.first { border-color: #b8860b; background: #fbeec2; }
  .dk-led b { font-size: 13px; letter-spacing: 1.5px; color: #6b4a24; display: block; } .dk-led .v { font-size: 22px; font-weight: 700; }
  .dk-led small { display: block; color: #5b4a33; font-size: 12px; }
  .dk-end { text-align: center; padding: 6px 0 2px; } .dk-end h1 { font-size: 30px; margin: 6px 0; } .dk-end p { font-size: 16px; margin: 4px 0; }
  #deskBox details summary { cursor: pointer; color: #6b4a24; font-size: 13px; letter-spacing: 1.5px; margin-top: 16px; }`;
  document.head.appendChild(Object.assign(document.createElement('style'), { textContent: css }));

  const btn = Object.assign(document.createElement('button'), { id: 'deskBtn', textContent: 'Tu despacho' });
  const desk = Object.assign(document.createElement('div'), { id: 'desk' });
  desk.innerHTML = '<div id="deskBox"></div>';
  document.body.append(btn, desk);
  const box = desk.firstChild;
  btn.onclick = () => desk.classList.add('open');
  desk.addEventListener('mousedown', e => { if (e.target === desk) desk.classList.remove('open'); });
  for (const ev of ['keydown', 'keyup', 'wheel', 'mousedown', 'mousemove']) desk.addEventListener(ev, e => e.stopPropagation());   // the map's keys stay off the desk

  let st = null;
  const picked = new Map();        // card index -> order
  let answers = {};                // offer id -> 'accept' | 'reject'
  let written = [];                // plain-word letters
  let warned = false;
  let edits = {};                  // card id -> {num, house}: what the person typed on a card
  let letterMsg = '';

  const plain = t => String(t || '').replace(/(\d)\.(\d)/g, '$1,$2').replace(/ PoE\b/g, ' pesos');   // the engine's figures, as the desk writes them
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const post = (url, body) => fetch(url, { method: 'POST', headers: { 'Content-Type': 'application/json' }, body: JSON.stringify(body) }).then(r => r.json());
  const lettersOut = () => Object.entries(answers).map(([id, a]) => a + ' ' + id).concat(written);
  const payload = () => ({ orders: [...picked.values()], letters: lettersOut() });

  function orderOf(i) {               // the engine's own example, with the person's number and choice put in it
    const c = st.cards[i], o = JSON.parse(JSON.stringify(c.order));
    const put = (path, v) => { let t = o; for (const k of path.slice(0, -1)) t = t[k]; t[path[path.length - 1]] = v; };
    const num = box.querySelector('[data-num="' + i + '"]'), sel = box.querySelector('[data-house="' + i + '"]');
    if (num && c.field) put(c.field.path, Number(num.value));
    if (sel && c.choose) put(c.choose.path, sel.value);
    return o;
  }
  function preview(i) {               // "quedaría en 28,03 pesos" under a price change
    const c = st.cards[i], el = box.querySelector('[data-prev="' + i + '"]'), num = box.querySelector('[data-num="' + i + '"]');
    if (!el || !num || !c.preview) return;
    const v = c.preview.base * (1 + Number(num.value) / 100);
    el.textContent = isFinite(v) ? '→ ' + c.preview.say.replace('{}', v.toLocaleString('es', { maximumFractionDigits: 2 })) : '';
  }

  const KIND = {
    say: ['lo que le dices', false], gremio: ['precio mínimo del gremio, en pesos', true], spy: ['(no hace falta escribir nada; cuesta 40 pesos)', false],
    marry: ['dote que pides, en pesos', true], marrytheirs: ['dote que ofreces, en pesos', true],
    borrow: ['cuántos pesos pides (al 5%, 8 vueltas)', true], loan: ['cuántos pesos prestas (al 5%, 8 vueltas)', true], gift: ['cuántos pesos regalas', true] };
  function kindHint() {
    const k = box.querySelector('#dkKind'), v = box.querySelector('#dkVal');
    if (!k || !v) return;
    v.placeholder = KIND[k.value][0]; v.disabled = k.value === 'spy';
  }

  const fmt = n => Math.round(n).toLocaleString('es');
  const HELP = { caudal: 'lo que vale la casa: la caja entera y las existencias a mitad de precio', mando: 'oficios del Cabildo, mociones, favor del Gobernador',
                 honra: 'matrimonios, gremio guardado, regalos, deudas pagadas', sombra: 'contrabando, espías, denuncias, regalos al Gobernador' };
  function ledgerStrip() {
    return '<div class="dk-led">' + (st.ledgers || []).map(r => '<div class="' + (r.rank === 1 && r.leader ? 'first' : '') + '" title="' + esc(HELP[r.key]) + '"><b>' +
      esc(r.name.toUpperCase()) + '</b><span class="v">' + fmt(r.value) + '</span> <span class="dk-dim">' + (r.rank ? r.rank + 'º de ' + r.of : '—') + '</span>' +
      '<small>' + (r.hidden ? 'secreto hasta el final del acto' : !r.leader ? 'nadie ha escrito aún en este libro' : r.rank === 1 ? 'tu casa va primera' : 'primera: ' + esc(r.leader) + ' (' + fmt(r.leader_value) + ')') + '</small><small>' + esc(HELP[r.key]) + '</small></div>').join('') + '</div>';
  }
  function renderEnd() {
    const n = st.laurels.length, best = Math.min(...st.ledgers.map(r => r.rank || 99));
    const title = st.fallen ? 'La casa ha caído' : n >= 3 ? 'La primera casa de Cartagena' : n === 2 ? 'Casa de dos laureles' : n === 1 ? 'Casa laureada' :
      best <= 5 ? 'Casa principal de la ciudad' : best <= 15 ? 'Una casa que sigue en pie' : 'Una casa entre tantas';
    let h = '<div id="deskHead"><h2>' + esc(st.house) + '</h2><span class="sub">vuelta ' + st.turn + ' de ' + st.end_turn + '</span><span class="x" id="deskClose">ver la ciudad ✕</span></div>';
    h += '<div class="dk-end"><h1>' + esc(title) + '</h1><p>' + (st.fallen ? esc(st.fallen) : 'Se cierra el primer acto: veinticuatro años desde las cenizas.') + '</p>' +
      (n ? '<p>Laurel de <b>' + st.laurels.map(esc).join('</b>, <b>') + '</b>.</p>' : st.fallen ? '' : '<p>Ningún laurel esta vez. El mejor puesto de la casa: ' + best + 'º.</p>') + '</div>';
    h += ledgerStrip();
    h += '<h3>LOS LIBROS DE LA CIUDAD</h3><div class="dk-row">' + st.ledgers.map(r => '<div class="dk-card"><b>' + esc(r.name) + '</b>' +
      r.top.map((t, i) => '<div class="dk-line"' + (t.house === st.house ? ' style="font-weight:700"' : '') + '>' + (i + 1) + '. ' + esc(t.house) + ' · ' + fmt(t.value) + '</div>').join('') + '</div>').join('') + '</div>';
    h += '<h3>LO QUE HIZO TU CASA</h3>' + (st.deeds.length ? '<table><tr><th>libro</th><th>hecho</th><th>veces</th><th>puntos</th></tr>' +
      st.deeds.map(d => '<tr><td>' + esc(d.ledger) + '</td><td>' + esc(d.words) + '</td><td>' + d.times + '</td><td>' + (d.points > 0 ? '+' : '') + d.points + '</td></tr>').join('') + '</table>'
      : '<p class="dk-line dk-dim">Nada quedó escrito en los libros de Mando, Honra ni Sombra.</p>');
    h += '<p class="dk-line dk-dim" style="margin-top:14px">Para otra partida: cierra el juego (Ctrl+C) y ábrelo de nuevo añadiendo --new</p>';
    box.innerHTML = h;
  }

  function render() {
    if (st && st.over) { renderEnd(); return; }
    const keep = {};                                 // the letter being written survives a redraw too
    for (const id of ['dkTo', 'dkKind', 'dkVal']) { const el = box.querySelector('#' + id); if (el) keep[id] = el.value; }
    if (!st) return;
    const others = st.houses.filter(h => !h.me);
    const houseOptions = others.map(h => '<option>' + esc(h.name) + '</option>').join('') + '<option>El Gobernador</option>';
    let h = '<div id="deskHead"><h2>' + esc(st.house) + '</h2><span class="sub">vuelta ' + st.turn + ' de ' + st.end_turn + ' · caja ' + fmt(st.gold) + ' pesos · partida guardada</span><span class="x" id="deskClose">ver la ciudad ✕</span></div>';

    h += ledgerStrip();
    if (st.last) h += '<p class="dk-line dk-dim">La vuelta pasada: ' + (st.last.words ? (st.last.words.length ? esc(st.last.words.join('; ')) : 'sin órdenes') + ' → ' + esc(plain(st.last.result))
      : esc(st.last.action) + ' → ' + esc(st.last.result)) + '</p>';   // a save from before the cards' words keeps the engine's
    for (const s of st.said || []) h += '<p class="dk-line dk-dim">En la plaza, ' + esc(s.name) + ': «' + esc(s.voice) + '»</p>';

    h += '<h3>CARTAS QUE ESPERAN RESPUESTA</h3>';
    if (st.letters.length) {
      h += '<div class="dk-row">' + st.letters.map(l => '<div class="dk-card"><b>' + esc(l.from) + '</b><small>' + esc(l.head) + (l.character ? ' · ' + esc(l.character.traits.join(', ')) + ' · quiere ' + esc(l.character.want_text) : '') + '</small>' +
        '<div class="dk-line">' + esc(l.terms) + '</div>' + (l.words ? '<div class="dk-line"><i>«' + esc(l.words) + '»</i></div>' : '') +
        '<button class="dk-btn alt' + (answers[l.id] === 'accept' ? ' on' : '') + '" data-ans="accept" data-id="' + l.id + '">Aceptar</button>' +
        '<button class="dk-btn alt bad' + (answers[l.id] === 'reject' ? ' on' : '') + '" data-ans="reject" data-id="' + l.id + '">Rechazar</button></div>').join('') + '</div>';
    } else h += '<p class="dk-line dk-dim">Ninguna. Nadie escribe a una casa que no ha escrito, tratado ni entrado en un gremio.</p>';
    for (const n of st.news) h += '<p class="dk-line">✉ <b>' + esc(n.from) + '</b>' + (n.who ? ' <span class="dk-dim">(' + esc(n.who) + ')</span>' : '') +
      (n.outcome ? ' ' + esc(n.outcome) : ' escribe: <i>«' + esc(n.words) + '»</i>') + '</p>';

    h += '<h3>ÓRDENES DE LA CASA · elige hasta ' + st.max_orders + '</h3>';
    let grp = null;
    st.cards.forEach((c, i) => {
      if (c.group !== grp) { h += (grp === null ? '' : '</div></div>') + '<div class="dk-grp"><h4>' + esc(c.group_name.toUpperCase()) + '</h4><div class="dk-ords">'; grp = c.group; }
      const e = edits[c.id] || {}, f = c.field, ch = c.choose;
      h += '<div class="dk-ord' + (picked.has(i) ? ' on' : '') + '" data-card="' + i + '"><div class="dk-ord-h"><b>' + esc(c.title) + '</b><span class="dk-tick">' + (picked.has(i) ? '✓ elegida' : 'elegir') + '</span></div>' +
        (c.what ? '<div class="dk-what">' + esc(c.what) + '</div>' : '') +
        (f ? '<div class="dk-set">' + esc(f.before) + ' <input type="number" data-num="' + i + '" step="' + (f.step || 'any') + '"' + (f.min != null ? ' min="' + f.min + '"' : '') + (f.max != null ? ' max="' + f.max + '"' : '') +
          ' value="' + esc(e.num != null ? e.num : f.value) + '"> ' + esc(f.after) + (c.preview ? ' <span class="dk-prev" data-prev="' + i + '"></span>' : '') + '</div>' : '') +
        (ch ? '<div class="dk-set">' + (ch.label ? esc(ch.label) + ' ' : '') + '<select data-house="' + i + '">' + ch.options.map(o => '<option value="' + esc(o.value) + '"' +
          ((e.house != null ? e.house : ch.value) === o.value ? ' selected' : '') + '>' + esc(o.label) + '</option>').join('') + '</select></div>' : '') +
        (c.facts.length ? '<div class="dk-facts">' + c.facts.map(esc).join(' · ') + '</div>' : '') +
        c.risk.map(r => '<div class="dk-risk">⚠ ' + esc(r) + '</div>').join('') + '</div>';
    });
    if (grp !== null) h += '</div></div>';

    h += '<h3>ESCRIBIR UNA CARTA (hasta ' + st.max_letters + ', contando las respuestas)</h3><div class="dk-card">' +
      'A <select id="dkTo">' + houseOptions + '</select> ' +
      '<select id="dkKind"><option value="say">unas palabras</option><option value="gremio">ofrecer un gremio (postura)</option>' +
      '<option value="spy">mandar averiguar sus libros</option><option value="marry">pedir a su hija para mi hijo (dote)</option>' +
      '<option value="marrytheirs">ofrecer a mi hija para su hijo (dote)</option><option value="borrow">pedir un préstamo (pesos)</option>' +
      '<option value="loan">ofrecer un préstamo (pesos)</option></select> ' +
      '<input id="dkVal" placeholder="palabras, o la cifra" style="width:300px"> <button class="dk-btn" id="dkAdd">Añadir</button>' +
      (letterMsg ? '<p class="dk-line" style="color:#a12a2a;font-weight:700">' + esc(letterMsg) + '</p>' : '') +
      '<div>' + written.map((w, i) => '<span class="dk-chip">' + esc(w) + '<span data-del="' + i + '">✕</span></span>').join('') + '</div></div>';

    h += '<details><summary>TU CASA Y TUS TRATOS</summary>' + st.household.map(l => '<p class="dk-line">' + esc(l.trim()) + '</p>').join('') +
      (st.dealings.length ? st.dealings.map(l => '<p class="dk-line">' + esc(l.trim()) + '</p>').join('') : '<p class="dk-line dk-dim">Sin tratos todavía.</p>') + '</details>';
    h += '<details><summary>LO QUE PROYECTAN LOS LIBROS (tres vueltas)</summary><pre>' + esc(st.options.join('\n')) + '</pre></details>';
    h += '<details><summary>LAS CASAS DE LA CIUDAD</summary><table><tr><th>#</th><th>casa</th><th>cabeza</th><th>carácter y deseo</th><th>en edad de casar</th><th>hace</th></tr>' +
      st.houses.map(x => '<tr class="' + (x.me ? 'me' : x.rival ? 'rival' : '') + '"><td>' + x.rank + '</td><td>' + esc(x.name) + (x.rival ? ' (rival)' : '') + '</td><td>' +
        esc(x.head) + ', ' + x.age + ' · ' + esc(x.temper) + '</td><td>' + (x.character ? esc(x.character.traits.join(', ')) + '<br><span class="dk-dim">quiere ' + esc(x.character.want_text) + '</span>' : '—') + '</td><td>' + (x.to_marry.map(c => esc(c.name) + ' ' + (c.sex === 'm' ? 'hijo' : 'hija') + ' ' + c.age).join(', ') || '—') +
        '</td><td>' + esc(x.makes.join(', ')) + '</td></tr>').join('') + '</table></details>';
    h += '<details><summary>CRÓNICA DE LA VUELTA</summary>' + (st.chronicle.map(l => '<p class="dk-line">' + esc(l) + '</p>').join('') || '<p class="dk-line dk-dim">Nada que contar.</p>') + '</details>';

    h += '<div id="deskSteward"></div><div id="deskFoot"><button class="dk-btn big" id="dkSeal">' + (st.decided ? 'La vuelta está sellada: pasarla' : 'Sellar la vuelta') + '</button>' +
      '<span id="deskCount"></span><span style="margin-left:auto" class="dk-dim">o deja las órdenes como están durante ' +
      '<select id="dkSkipN"><option>2</option><option selected>4</option><option>8</option></select> vueltas ' +
      '<button class="dk-btn alt" id="dkSkip" title="La casa sigue con sus órdenes. Se detiene si llega una carta o pasa algo.">Pasar vueltas</button></span></div>';
    box.innerHTML = h;
    for (const id in keep) { const el = box.querySelector('#' + id); if (el) el.value = keep[id]; }
    st.cards.forEach((c, i) => preview(i));
    kindHint();
    count();
  }

  function count() {
    const el = box.querySelector('#deskCount');
    if (el) el.textContent = picked.size + ' de ' + st.max_orders + ' órdenes · ' + lettersOut().length + ' de ' + st.max_letters + ' cartas' +
      (picked.size + lettersOut().length === 0 ? ' · sin órdenes, la casa sigue como está' : '');
  }

  box.addEventListener('click', async e => {
    const t = e.target;
    if (t.id === 'deskClose') { desk.classList.remove('open'); return; }
    if (t.dataset.ans) {
      const id = t.dataset.id;
      if (answers[id] === t.dataset.ans) delete answers[id];
      else if (answers[id] || lettersOut().length < st.max_letters) answers[id] = t.dataset.ans;
      warned = false; render(); return;
    }
    if (t.dataset.del) { written.splice(Number(t.dataset.del), 1); warned = false; render(); return; }
    if (t.id === 'dkAdd') {
      const fail = m => { letterMsg = m; render(); box.querySelector('#dkVal').focus(); };
      if (lettersOut().length >= st.max_letters) return fail('Ya van ' + st.max_letters + ' cartas esta vuelta. Quita una (✕) para escribir otra.');
      const to = box.querySelector('#dkTo').value, kind = box.querySelector('#dkKind').value, val = box.querySelector('#dkVal').value.trim();
      const good = st.good || 'clothing';
      const line = kind === 'say' ? (val ? 'say ' + to + ': ' + val : '') : kind === 'spy' ? 'spy ' + to :
        !val || isNaN(Number(val)) ? '' : kind === 'gremio' ? 'gremio ' + to + ' ' + val : kind === 'marry' ? 'marry ' + to + ' ' + val + ' mine' :
        kind === 'marrytheirs' ? 'marry ' + to + ' ' + val : kind === 'gift' ? 'gift ' + to + ' ' + val : kind + ' ' + to + ' ' + val + ' 5 8';
      if (kind === 'marry' || kind === 'marrytheirs') {            // the engine refuses a match with nobody of age: say so here
        const mine = st.houses.find(x => x.me), theirs = st.houses.find(x => x.name === to);
        const need = kind === 'marry' ? ['m', 'f'] : ['f', 'm'], has = (x, sex) => x && x.to_marry.some(c => c.sex === sex);
        const rule = ' Un hijo casa desde los 18 años, una hija desde los 15.';
        if (!has(mine, need[0])) return fail('Tu casa no tiene ' + (need[0] === 'm' ? 'hijo soltero' : 'hija soltera') + ' en edad de casar.' + rule);
        if (!has(theirs, need[1])) return fail(to + ' no tiene ' + (need[1] === 'm' ? 'hijo soltero' : 'hija soltera') + ' en edad de casar. Mira «Las casas de la ciudad».');
      }
      if (!line) return fail(KIND[kind][1] ? 'Aquí va una cifra en pesos, no palabras. Para escribirle unas palabras, elige «unas palabras».' : 'Escribe lo que le dices.');
      written.push(line); letterMsg = ''; box.querySelector('#dkVal').value = ''; warned = false; render(); return;
    }
    if (t.id === 'dkSeal') { seal(); return; }
    if (t.id === 'dkSkip') { skip(Number(box.querySelector('#dkSkipN').value)); return; }
    if (t.tagName === 'INPUT' || t.tagName === 'SELECT' || t.tagName === 'SUMMARY' || t.tagName === 'OPTION') return;
    const card = t.closest('[data-card]');
    if (card) {
      const i = Number(card.dataset.card);
      if (picked.has(i)) picked.delete(i); else if (picked.size < st.max_orders) picked.set(i, orderOf(i));
      else { const el = box.querySelector('#deskCount'); el.textContent = 'Solo ' + st.max_orders + ' órdenes por vuelta: quita una para elegir otra.'; el.style.color = '#a12a2a'; return; }
      card.classList.toggle('on', picked.has(i)); card.querySelector('.dk-tick').textContent = picked.has(i) ? '✓ elegida' : 'elegir'; warned = false; count();
    }
  });
  box.addEventListener('input', e => { if (e.target.dataset.num != null) preview(Number(e.target.dataset.num)); });
  box.addEventListener('change', e => {
    if (e.target.id === 'dkKind') { letterMsg = ''; kindHint(); return; }
    const i = e.target.dataset.num != null ? e.target.dataset.num : e.target.dataset.house;
    if (i != null) { const id = st.cards[i].id; edits[id] = edits[id] || {}; if (e.target.dataset.num != null) edits[id].num = e.target.value; else edits[id].house = e.target.value; }
    if (i != null && picked.has(Number(i))) { picked.set(Number(i), orderOf(Number(i))); warned = false; }
  });

  async function runTurn() {
    desk.classList.remove('open');
    btn.textContent = st.hood_secs ? 'La ciudad decide… tus vecinos piensan, cerca de ' + Math.max(20, st.hood_secs) + ' s' : 'La ciudad decide…';
    await turn();                                   // the page's own turn
    await refresh(true);
  }

  function said(i) {                  // "Precio de la ropa · -20 %", "Hacer un regalo · 40 pesos · a Minas del Chocó"
    const c = st.cards[i], num = box.querySelector('[data-num="' + i + '"]'), sel = box.querySelector('[data-house="' + i + '"]');
    return [c.title].concat(num && c.field ? [num.value + ' ' + c.field.after] : [], sel && c.choose ? [(c.choose.label ? c.choose.label + ' ' : '') + sel.options[sel.selectedIndex].text] : []).join(' · ');
  }

  async function seal() {
    if (st.decided) { await runTurn(); return; }     // sealed already (a reload, a failed step): run the turn
    const out = box.querySelector('#deskSteward'), b = box.querySelector('#dkSeal');
    for (const i of picked.keys()) picked.set(i, orderOf(i));
    const body = payload();
    b.disabled = true;
    if (!warned && (body.orders.length || body.letters.length)) {
      const p = await post('/api/seat/preview', body);
      if (p.error) { out.innerHTML = '<p class="dk-line" style="color:#a12a2a">' + esc(p.error) + '</p>'; b.disabled = false; return; }
      const mine = [...picked.keys()];               // the scribe answers the orders in the order they were given, then the letters
      out.innerHTML = '<h3>TU ESCRIBANO DICE</h3>' + p.results.map((r, k) => '<div class="dk-card ' + (r.ok ? 'on' : 'no') + '" style="margin-bottom:6px"><b>' +
        esc(k < mine.length ? said(mine[k]) : r.text) + '</b><small>' + (r.ok ? 'pasará: ' : 'SERÁ RECHAZADA: ') + esc(plain(r.message)) + '</small></div>').join('');
      warned = true; b.textContent = 'Enviar y pasar la vuelta'; b.disabled = false; return;
    }
    const d = await post('/api/seat/decide', body);
    if (d.error) { out.innerHTML = '<p class="dk-line" style="color:#a12a2a">' + esc(d.error) + '</p>'; b.disabled = false; return; }
    out.innerHTML = '<p class="dk-line">La ciudad decide… (si un modelo juega a tus vecinos, puede tardar un minuto)</p>';
    desk.classList.remove('open');
    btn.textContent = st.hood_secs ? 'La ciudad decide… tus vecinos piensan, cerca de ' + Math.max(20, st.hood_secs) + ' s' : 'La ciudad decide…';
    await turn();                                   // the page's own turn
    await refresh(true);
  }

  async function skip(n) {                            // the house keeps its orders; stop when somebody writes or the game ends
    desk.classList.remove('open');
    for (let i = 0; i < n; i++) {
      btn.textContent = 'Pasan las vueltas… ' + (i + 1) + ' de ' + n;
      if (!st.decided) { const d = await post('/api/seat/decide', { orders: [], letters: [] }); if (d.error) break; }
      await turn();
      await refresh(false);
      if (st.over || (st.letters && st.letters.length) || (st.news && st.news.length)) break;
    }
    await refresh(true);
  }

  async function refresh(open) {
    const r = await fetch('/api/seat/state');
    if (!r.ok) { btn.textContent = 'El despacho no responde (error ' + r.status + '): avisa y reinicia el juego'; return; }
    st = await r.json();
    if (IS3D && !followed && st.house) { followed = true; vista().then(v => v && v.followHouse(st.house)); }   // the eye goes to the seat's own head
    picked.clear(); answers = {}; written = []; warned = false; edits = {}; letterMsg = '';
    if (st.over) { btn.textContent = st.fallen ? 'La casa ha caído' : 'Fin del primer acto'; render(); if (open) setTimeout(() => desk.classList.add('open'), 1800); return; }
    btn.textContent = 'Tu despacho · vuelta ' + st.turn + (st.letters && st.letters.length ? ' · ' + st.letters.length + ' carta(s)' : '');
    render();
    if (open) setTimeout(() => desk.classList.add('open'), 1800);     // let the city be seen first
  }

  refresh(true);
})();
