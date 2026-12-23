/* seat/places.js -- the places on the map (docs/view/SEAT_UI_PLAN.md, stage S3; ruling V21). On the seat's 3D screen
   every house's works stands on a building of its own (the server's lots, /api/spectate/places) and flies the house's
   colour: the seat's own in gold, larger, with its name. Where no building stands near a lot (in 1586 much of the town
   is still open ground), the lot itself is staked out, four posts and a cord, and the flag stands in it. A click on a marked building chooses it (the dock opens its
   sheet); the small plan in the corner shows the whole town, the places and where the eye is, and a click on it moves
   the eye. The view only reads: nothing here sends an order. Loaded before seat/dock.js, which drives it through
   window.SeatPlaces; the 3D page's own things come from window.Vista3D.kit(). */
(function () {
  'use strict';
  const NEAR = 4;                    // tiles from a lot to the building that takes its mark, at most; farther, the mark stands on the ground
  const GOLD = '#f2c14e', WOOD = '#3b2a1a';
  const LOT = 1.7;                   // a staked lot's side, in tiles
  const PLAN_W = 200;                // the small plan's width on the screen, in px
  let V = null, K = null, me = '', houses = [], places = [], tiedMap = null;
  let show = 'all', sel = null, hov = null, mesh = null, gem = null, tags = null, plan = null, planBase = null, planAt = 0, v3 = null, checkAt = 0;
  try { show = localStorage.getItem('c16.places') === 'mine' ? 'mine' : 'all'; } catch (e) { /* no store: all houses */ }

  function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
  function colourOf(name) {          // the head's accent, as the 3D page picks it (people.accent.palette), so a house's flag is its head's sash; never the seat's gold
    const pal = (((K.vox.people || {}).accent || {}).palette || ['#b5466e', '#2e8b74', '#9b5bb0', '#2f74b5', '#d9822b', '#6a9a2e']).filter(c => c.toLowerCase() !== '#e0b030');
    let k = hash(name + '·accent'); k = Math.imul(k ^ (k >>> 16), 0x45d9f3b) >>> 0; k = (k ^ (k >>> 16)) >>> 0;
    return pal[k % pal.length];
  }
  const footDist = (p, x, z) => Math.hypot(Math.max(p.c - x, 0, x - (p.c + (p.w || 1))), Math.max(p.r - z, 0, z - (p.r + (p.d || 1))));
  const cap = s => { s = String(s || ''); return s ? s[0].toUpperCase() + s.slice(1) : s; };
  const same = (a, b) => !!a && !!b && a.house === b.house && a.n === b.n;
  const shown = () => places.filter(p => show === 'all' || p.mine || same(p, sel));

  function tie() {                   // each place to a building of its own on the map: the nearest one no other place has taken, the seat's first
    K = V.kit(); tiedMap = K.map;
    const vs = K.vs || 1, cand = (K.map.placements || []).filter(p => !p.landmark && !p.wall && (K.sprites[p.sprite] || {}).kind === 'buildings');
    const taken = new Set();
    places = [];
    for (const h of houses.slice().sort((a, b) => (b.name === me) - (a.name === me))) {
      const mine = h.name === me, col = mine ? GOLD : colourOf(h.name);
      for (const w of h.works.length ? h.works : [{ n: -1, name: 'casa', type: 'home', at: h.home, plot: h.plot }]) {
        const x = (w.at[0] + 0.5) * vs, z = (w.at[1] + 0.5) * vs;
        let best = w.plot ? (K.map.placements || []).find(p => !taken.has(p) && p.c === w.plot[0] * vs && p.r === w.plot[1] * vs) || null : null, bd = NEAR;   // the building the server named, where it is drawn
        if (!best) for (const p of cand) { if (taken.has(p)) continue; const d = footDist(p, x, z); if (d < bd) { bd = d; best = p; } }
        if (best) taken.add(best);
        places.push({ house: h.name, id: h.id, mine, bankrupt: h.bankrupt, n: w.n, name: w.name, type: w.type, at: w.at, plot: best, col,
                      x: best ? best.c + (best.w || 1) / 2 : x, z: best ? best.r + (best.d || 1) / 2 : z, top: best ? K.heightOf(best, K.sprites[best.sprite]) : 0 });
      }
    }
    for (const p of places) {              // two works of one name in one house: the first, the second (S2, finding 7)
      const twins = places.filter(x => x.house === p.house && x.name === p.name && x.n >= 0);
      p.nth = twins.length > 1 ? twins.indexOf(p) + 1 : 0;
    }
    planBase = null;
  }

  let drawn = [], grow = 1;            // the places the mesh holds, and how much larger than life the flags are drawn (they grow as the eye draws back)
  function draw() {                  // the flags: a pole and a banner a place, one mesh for all of them
    const T = K.THREE;
    drawn = shown();
    if (mesh) { K.scene.remove(mesh); mesh.geometry.dispose(); mesh.material.dispose(); mesh = null; }
    if (drawn.length) {
      mesh = new T.InstancedMesh(new T.BoxGeometry(1, 1, 1), new T.MeshBasicMaterial({ fog: false }), drawn.length * 11);
      mesh.frustumCulled = false; mesh.renderOrder = 2;
      K.scene.add(mesh);
      fill();
    }
    if (!gem) { gem = new T.Mesh(new T.OctahedronGeometry(0.3), new T.MeshBasicMaterial({ color: '#ffffff', fog: false })); gem.visible = false; gem.frustumCulled = false; K.scene.add(gem); }
    label();
  }
  function fill() {
    const T = K.THREE, m = new T.Matrix4(), q = new T.Quaternion(), c = new T.Color(), pos = new T.Vector3(), sc = new T.Vector3(), g = grow;
    let i = 0;
    const put = (x, y, z, w, h, d, col) => { m.compose(pos.set(x, y, z), q, sc.set(w, h, d)); mesh.setMatrixAt(i, m); mesh.setColorAt(i, c.set(col)); i++; };
    for (const p of drawn) {
      const big = p.mine, k = Math.max(1, big ? g : g * 0.9), pole = (big ? 2.1 : 1.5) * k, bw = (big ? 0.95 : 0.8) * k, bh = (big ? 0.6 : 0.5) * k, y0 = p.top;   // the others' banners are large enough to keep their colour from far (studio review, 2026-12-23)
      p.flagY = y0 + pole;                                           // where its name hangs, and where a click looks for it
      put(p.x, y0 + pole / 2, p.z, 0.07 * k, pole, 0.07 * k, WOOD);
      put(p.x + bw / 2, y0 + pole - bh / 2, p.z, bw, bh, 0.09 * k, p.bankrupt ? '#6b6258' : p.col);
      put(p.x, y0 + pole + 0.06 * k, p.z, 0.16 * k, 0.16 * k, 0.16 * k, big ? '#fff6d8' : WOOD);
      if (!p.plot) {                                                 // no building here yet: the lot staked out, a post at each corner and a cord round it
        const a = LOT / 2, cord = big ? '#fff6d8' : '#d8c9a0';
        for (const [sx, sz] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) put(p.x + sx * a, 0.24, p.z + sz * a, 0.1, 0.48, 0.1, WOOD);
        for (const sz of [-1, 1]) put(p.x, 0.36, p.z + sz * a, LOT, 0.05, 0.05, cord);
        for (const sx of [-1, 1]) put(p.x + sx * a, 0.36, p.z, 0.05, 0.05, LOT, cord);
      }
    }
    mesh.count = i;
    mesh.instanceMatrix.needsUpdate = true; if (mesh.instanceColor) mesh.instanceColor.needsUpdate = true;
  }

  function label() {                 // the names: the seat's own works always, and the place chosen or under the mouse
    if (!tags) return;
    const want = shown().filter(p => p.mine || same(p, sel) || same(p, hov));
    tags.innerHTML = want.map(p => '<div class="pl-tag' + (p.mine ? ' mine' : '') + (same(p, sel) ? ' sel' : '') + '">' +
      (p.mine ? '' : '<i style="background:' + p.col + '"></i>' + esc(p.house) + ' · ') + esc(p.mine ? cap(p.name) : p.name) + (p.nth ? ' ' + p.nth : '') + '</div>').join('');
    [...tags.children].forEach((el, i) => { el._p = want[i]; });
  }
  const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));

  function screen(x, y, z) {         // a spot of the town on the picture, in px; null behind the eye
    v3.set(x, y, z).project(K.camera);
    if (v3.z > 1) return null;
    const cv = K.canvas;
    return [(v3.x + 1) / 2 * cv.clientWidth, (1 - v3.y) / 2 * cv.clientHeight];
  }
  function frame(now) {
    if (!K || !places.length) return;
    if (now - checkAt > 700) { checkAt = now; if (V.kit().map !== tiedMap) { tie(); draw(); } }   // the 1586 layer changed the town: the marks move to the new buildings
    const want = Math.min(4.5, Math.max(1, K.camera.position.distanceTo(K.controls.target) / 24));   // from far a flag is drawn larger, so the houses are still told apart
    if (mesh && Math.abs(want - grow) / grow > 0.08) { grow = want; fill(); }
    for (const el of tags.children) {
      const p = el._p, s = p && screen(p.x, p.flagY + 0.35, p.z);
      el.style.display = s ? '' : 'none';
      if (s) { el.style.left = s[0] + 'px'; el.style.top = s[1] + 'px'; }
    }
    const g = sel && places.find(p => same(p, sel));
    if (gem) gem.visible = !!g;
    if (g && gem) { gem.position.set(g.x, g.flagY + (0.75 + Math.sin(now / 320) * 0.12) * grow, g.z); gem.rotation.y = now / 700; gem.scale.setScalar(grow); }
    if (now - planAt > 250) { planAt = now; drawPlan(); }
  }

  /* ------------------------------------------------------------ the hand: over a place, and a click on it */
  function pick(e) {                 // the place whose flag, or whose building, is nearest the mouse on the picture
    const b = K.canvas.getBoundingClientRect(), mx = e.clientX - b.left, my = e.clientY - b.top;
    let best = null, bd = 30;
    for (const p of shown()) {
      for (const y of [p.flagY - 0.15, p.plot ? p.top * 0.5 : 0.3]) { const s = screen(p.x, y, p.z); if (!s) continue; const d = Math.hypot(s[0] - mx, s[1] - my); if (d < bd) { bd = d; best = p; } }
    }
    return best;
  }
  function pickDeep(e) {             // no flag near: the building the ray meets, if it is a place
    if (!K.city) return null;
    const T = K.THREE, b = K.canvas.getBoundingClientRect(), rc = new T.Raycaster();
    rc.setFromCamera(new T.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1), K.camera);
    const hit = rc.intersectObject(K.city, false)[0];
    if (!hit) return null;
    const x = hit.point.x, z = hit.point.z;
    return shown().find(p => p.plot && footDist(p.plot, x, z) < 0.5) || null;
  }
  function choose(p, quiet) {
    sel = p ? { house: p.house, n: p.n } : null;
    if (show !== 'all') draw(); else label();
    planAt = 0;
    if (!quiet) window.dispatchEvent(new CustomEvent('seat:place', { detail: p ? { house: p.house, mine: p.mine, n: p.n, name: p.name, type: p.type } : null }));
  }
  function wire() {
    const cv = K.canvas;
    let down = null;
    cv.addEventListener('pointerdown', e => { down = e.button === 0 ? [e.clientX, e.clientY, performance.now()] : null; });
    cv.addEventListener('pointerup', e => {
      if (!down || !K || Math.hypot(e.clientX - down[0], e.clientY - down[1]) > 5 || performance.now() - down[2] > 450) { down = null; return; }
      down = null;
      const p = pick(e) || pickDeep(e);
      if (p) choose(p); else if (sel) choose(null);
    });
    cv.addEventListener('pointermove', e => {
      if (e.buttons || !K) return;
      const p = pick(e);
      if (!same(p, hov) && (p || hov)) { hov = p ? { house: p.house, n: p.n } : null; cv.style.cursor = p ? 'pointer' : ''; label(); }
    });
  }

  /* ------------------------------------------------------------ the small plan */
  const hex = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16));
  function basePlan() {              // the town from straight above, a pixel a tile: the ground's own colours, the buildings darker
    const M = K.map, cols = M.cols, rows = M.rows, cv = document.createElement('canvas');
    cv.width = cols; cv.height = rows;
    const ctx = cv.getContext('2d'), img = ctx.createImageData(cols, rows), G = K.vox.ground || {}, memo = {};
    const rgb = code => memo[code] || (memo[code] = hex((Array.isArray(G[code]) && G[code][0]) || '#8a8a80'));
    for (let i = 0; i < cols * rows; i++) { const c = rgb(M.tiles[i]); img.data[i * 4] = c[0]; img.data[i * 4 + 1] = c[1]; img.data[i * 4 + 2] = c[2]; img.data[i * 4 + 3] = 255; }
    ctx.putImageData(img, 0, 0);
    const vs = K.vs || 1;
    for (const p of M.placements || []) {
      const kind = (K.sprites[p.sprite] || {}).kind;
      if (kind !== 'buildings' && !p.wall) continue;
      ctx.fillStyle = p.wall ? '#5d564c' : p.landmark ? '#f4ead2' : p.stage && p.stage !== 'descuidada' ? '#6f6257' : '#9c4f38';
      ctx.fillRect(p.c / vs, p.r / vs, Math.max(1, (p.w || 1) / vs), Math.max(1, (p.d || 1) / vs));
    }
    return cv;
  }
  function drawPlan() {
    if (!plan || !K) return;
    if (!planBase) planBase = basePlan();
    const cv = plan.querySelector('canvas'), M = K.map, k = cv.width / M.cols, ctx = cv.getContext('2d'), vs = K.vs || 1;
    ctx.imageSmoothingEnabled = false;
    ctx.drawImage(planBase, 0, 0, cv.width, cv.height);
    const dot = (p, r, fill, edge) => { ctx.beginPath(); ctx.arc(p.x / vs * k, p.z / vs * k, r, 0, 7); ctx.fillStyle = fill; ctx.fill(); if (edge) { ctx.lineWidth = 2; ctx.strokeStyle = edge; ctx.stroke(); } };
    const list = shown();
    for (const p of list) if (!p.mine) dot(p, 4.5, p.bankrupt ? '#6b6258' : p.col, 'rgba(30,22,14,.7)');
    for (const p of list) if (p.mine) dot(p, 8, GOLD, '#1e160e');
    const s = sel && places.find(p => same(p, sel));
    if (s) { ctx.beginPath(); ctx.arc(s.x / vs * k, s.z / vs * k, 13, 0, 7); ctx.lineWidth = 3; ctx.strokeStyle = '#fff'; ctx.stroke(); }
    const t = K.controls.target, e = K.camera.position, ex = t.x / vs * k, ez = t.z / vs * k, dx = e.x - t.x, dz = e.z - t.z, dl = Math.hypot(dx, dz) || 1;
    ctx.strokeStyle = '#fff'; ctx.lineWidth = 3;                       // the eye: a ring where it looks, a stroke toward where it stands
    ctx.beginPath(); ctx.arc(ex, ez, 9, 0, 7); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(ex + dx / dl * 9, ez + dz / dl * 9); ctx.lineTo(ex + dx / dl * 22, ez + dz / dl * 22); ctx.stroke();
  }
  function makePlan() {
    const wrap = document.getElementById('stageWrap') || document.body, M = K.map, h = Math.round(PLAN_W * M.rows / M.cols);
    plan = document.createElement('div'); plan.id = 'plPlan';
    plan.innerHTML = '<canvas width="' + PLAN_W * 2 + '" height="' + h * 2 + '" style="width:' + PLAN_W + 'px;height:' + h + 'px" title="El plano de la ciudad: un clic lleva la vista allí"></canvas>' +
      '<div id="plFoot"><button data-show="mine">mis obras</button><button data-show="all">todas las casas</button></div>';
    wrap.appendChild(plan);
    for (const ev of ['pointerdown', 'pointerup', 'mousedown', 'wheel', 'dblclick', 'contextmenu']) plan.addEventListener(ev, e => e.stopPropagation());
    plan.querySelector('canvas').addEventListener('click', e => {
      const cv = e.currentTarget, b = cv.getBoundingClientRect(), vs = K.vs || 1;
      V.look((e.clientX - b.left) / b.width * M.cols * vs - 0.5, (e.clientY - b.top) / b.height * M.rows * vs - 0.5);
      planAt = 0;
    });
    plan.querySelector('#plFoot').addEventListener('click', e => { const s = e.target.dataset.show; if (s) api.setShow(s); });
    foot();
  }
  function foot() { if (plan) for (const b of plan.querySelectorAll('[data-show]')) b.classList.toggle('on', b.dataset.show === show); }

  const css = `
  #plTags { position: absolute; inset: 0; pointer-events: none; overflow: hidden; }
  .pl-tag { position: absolute; transform: translate(-50%, -100%); white-space: nowrap; font: 12px Georgia, serif; color: #f4ead2; background: rgba(30, 22, 14, .82); border: 1px solid #6b4a24; border-radius: 4px; padding: 1px 7px; }
  .pl-tag.mine { font-weight: 700; font-size: 13px; color: #2a1c12; background: rgba(242, 193, 78, .94); border-color: #2a1c12; }
  .pl-tag.sel { outline: 2px solid #fff; }
  .pl-tag i { display: inline-block; width: 9px; height: 9px; margin-right: 5px; border: 1px solid #f4ead2; vertical-align: -1px; }
  #plPlan { position: absolute; top: 10px; left: 10px; z-index: 5; background: #2a1c12; border: 2px solid #f2c14e; border-radius: 6px; padding: 4px; box-shadow: 0 2px 10px rgba(0, 0, 0, .45); }
  #plPlan canvas { display: block; cursor: crosshair; image-rendering: pixelated; border-radius: 3px; }
  #plFoot { display: flex; gap: 4px; margin-top: 4px; }
  #plFoot button { flex: 1; font: 11px Georgia, serif; padding: 3px 2px; border: 1px solid #6b4a24; border-radius: 4px; background: #3b2a1a; color: #c9b48a; cursor: pointer; }
  #plFoot button.on { background: #f2c14e; color: #2a1c12; border-color: #f2c14e; font-weight: 700; }
  @media (max-height: 640px) { #plPlan { display: none; } }`;

  const api = window.SeatPlaces = {
    /* Start once the 3D page is up: v is window.Vista3D. */
    start(v) {
      if (V || !v || !v.kit) return;
      V = v; K = V.kit(); v3 = new K.THREE.Vector3();
      document.head.appendChild(Object.assign(document.createElement('style'), { textContent: css }));
      tags = Object.assign(document.createElement('div'), { id: 'plTags' });
      (document.getElementById('stageWrap') || document.body).appendChild(tags);
      wire();
      V.eachFrame(frame);
    },
    /* Read the places again (after every turn): house is the seat's own. */
    async load(house) {
      if (!V) return;
      me = house || me;
      const r = await fetch('/api/spectate/places').catch(() => null);
      if (!r || !r.ok) return;
      houses = (await r.json()).houses || [];
      for (let i = 0; i < 240 && !(V.kit().map && V.kit().city); i++) await new Promise(r => setTimeout(r, 500));   // the city is still being built
      if (!V.kit().map) return;
      tie(); draw();
      if (!plan) makePlan();
      planAt = 0;
      document.body.dataset.places = String(places.length);
    },
    setShow(s) { show = s === 'mine' ? 'mine' : 'all'; try { localStorage.setItem('c16.places', show); } catch (e) { /* not kept */ } if (K) draw(); foot(); planAt = 0; },
    /* The eye to a place, and the place chosen: one of a house's works by its number in the house's list (n) or by its name (the first of that name), or the house itself. */
    go(house, name, n) {
      const p = (n != null && places.find(x => x.house === house && x.n === n)) || places.find(x => x.house === house && (name == null || x.name === name)) || places.find(x => x.house === house);
      if (!p) return null;
      choose(p, true);
      V.look(p.x / (K.vs || 1) - 0.5, p.z / (K.vs || 1) - 0.5);
      return p;
    },
    clear() { if (sel) choose(null, true); },
    of: house => places.filter(p => p.house === house).map(p => ({ n: p.n, name: p.name, type: p.type, at: p.at, onBuilding: !!p.plot })),
    /* For tools/qa/seat_dock.mjs: where a place's flag is on the page, in px, and what stands where. */
    where(house, name) { const p = shown().find(x => x.house === house && (name == null || x.name === name)); if (!p) return null; const s = screen(p.x, p.flagY - 0.15, p.z), b = K.canvas.getBoundingClientRect(); return s ? [b.left + s[0], b.top + s[1]] : null; },
    probe: () => ({ places: places.length, shown: shown().length, tied: places.filter(p => p.plot).length, plots: new Set(places.filter(p => p.plot).map(p => p.plot.c + ',' + p.plot.r)).size,
                    mine: places.filter(p => p.mine).map(p => ({ name: p.name, at: p.at, tied: !!p.plot, screen: screen(p.x, p.flagY, p.z) })), show, sel }),
  };
})();
