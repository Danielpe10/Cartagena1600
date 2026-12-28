/* Cartagena 1600, the city in blocks: stage 1 of docs/view/VISTA_3D_PLAN.md.

   A second view of the same simulation. It reads /api/spectate/map (tiles and the placed buildings),
   /api/spectate/state (the houses and their errands), /api/spectate/thoughts, and its look from
   /api/spectate/voxels (studio/voxels.json). It changes nothing in the game except by asking for the next
   turn, as /spectate does (studio hard rule: the view only reads the simulation).

   One picture tile is one unit: x = picture column, z = picture row, y up. The camera sits where the
   isometric view's eye is (high column, high row), so the two views face the city the same way.

   Stage 1 draws plain boxes: every building is a block body and a stepped roof, its height read from its own
   2D sprite, so the skyline follows the approved art without new drawing. People are box figures drawn in
   code (ruling V18). Everything static is one instanced mesh: one draw call for the whole city. */
import * as THREE from 'three';
import { OrbitControls } from 'three/addons/controls/OrbitControls.js';

const Q = new URLSearchParams(location.search);
let SPEED = Math.max(3, parseFloat(Q.get('speed') || '12'));     // seconds a turn, as /spectate
const SHOT = Q.get('shot');                                        // tools/qa/shots3d.py: fixed view, no turns
// The human seat (VISTA_PLAN F; tools/seat_play.py serves this page at /play3d with static/seat.js, the desk): the turn
// waits for the desk's seal, so the city never steps by itself, and space or the right arrow do not move it; the hour
// holds at mid-morning while the desk is open and plays one day through after each sealed turn; the follow camera keeps
// to the seat's own head of house; a room opened from here leads back here.
const SEAT = location.pathname.replace(/\/+$/, '') === '/play3d';
let paused = Q.get('auto') === '0' || !!SHOT || SEAT;
let seatHouse = null, seatDay = -Infinity;                         // the seat's house (seat.js says which) and when its last turn's day began
const PANEL = Q.get('panel') !== '0';
// One switch for every effect (docs/view/VISTA_PLAN.md, A7; the isometric page's fx=0): ?fx=0 shows the bare city under
// its light. Off with it: the darkened corners, the sea's edge, clouds, rain, wind in the trees and ships, smoke and
// crews, boats and the salute, the crowd that follows the city (everyone out, near home), and the short sounds' places
// (they play as before places, Daniel 2026-12-14). Kept: the light, day and night, shadows, the waves, the people,
// the notables, the screen, the music and the sound bed (they have their own switches). With fx=0 one effect can be
// had back by its own switch set to 1 (fx=0&boats=1, which brings the salute back seen and placed), for a
// before-and-after picture. Two have no switch of their own and come back only with the rest: the crowd that follows
// the city, and the short sounds' places (studio QA, 2026-12-17).
const FX = Q.get('fx') !== '0';
const fxOn = k => FX ? Q.get(k) !== '0' : Q.get(k) === '1';
const CROWD =parseInt(Q.get('crowd') || '60', 10);
const MUSIC = Q.get('music') !== '0' && !SHOT && Q.get('perf') !== '1' && !!window.Music;   // the town's music, as /spectate plays it, with its rests (static/music.js); ?music=0 for none (Daniel, 2026-12-16)
const AMB = Q.get('amb') !== '0' && !SHOT && Q.get('perf') !== '1' && !!window.Ambience;   // the wind, the rain, the sea (static/ambience.js, as /spectate); key m mutes; it waits for a click
const SHOW_FPS = Q.get('fps') === '1' || !!SHOT;
// The contact sheet (plan, stage 2.2): sheet=N, or shot=sheetN for tools/voxel/voxel.py, stands one of every kind in
// rows on a bare floor instead of the city, each under its sprite id. No turns are played and nothing is asked of the game.
const SHEET = parseInt(Q.get('sheet') || (/^sheet\d+$/.test(SHOT || '') ? SHOT.slice(5) : '0'), 10) || 0;
const BARE = !!SHEET;                                               // the picture alone: the contact sheet. Otherwise the screen: bar, voices, deals, ticker (docs/view/VISTA_PLAN.md, A1)
if (BARE || (Q.get('embed') === '1' && window.parent !== window)) document.body.classList.add('bare');   // also the room in the seat's frame: the picture alone, the seat's screen has the rest
else if (!PANEL) document.body.classList.add('nopanel');            // ?panel=0 hides the side panel only, as on /spectate (Daniel, 2026-12-21, question 15)
if (SHEET) document.getElementById('hud').classList.remove('hide');   // the sheet's own line says which page it is
if (BARE) document.getElementById('help').classList.add('hide');   // the picture alone: no help line over it (it lay on every page of the contact sheet)
// Measuring only (tools/qa/fps3d.mjs, plan section 13); never set on a stream. perf=1 fills window.__perf;
// shadows=frame|once|off, px=<pixel ratio>, labels=0, move=0 and view=<a SHOTS name> each switch one cost off.
const PERF = Q.get('perf') === '1' ? (window.__perf = { gaps: [], move: 0, draw: 0, tags: 0, n: 0 }) : null;

const WALKABLE = new Set([1, 4, 5, 6, 7, 11, 14, 15, 16, 17]);   // as /spectate
const T = { WATER: 0, STREET: 1, BUILDING: 2, WALL: 3 };
const DIRS4 = [[1, 0], [0, 1], [-1, 0], [0, -1]];

let STAGES = {};                                                   // /api/spectate/stages: stage -> building -> the family it is drawn as
let MAP = null, VOX = null, SPR = {}, SIM_COLS = 80, SIM_ROWS = 48, VS = 1, COLS = 80, ROWS = 48, PLAN = false;
let B = 0.25;                                                      // one block, in picture tiles
let walk = null, walkList = [], state = null, lastThoughtId = 0, stepping = false, ended = null, turnStart = 0;
let cityMesh = null, mapRev = null, mapWant = null;                 // mapWant: the newest town a turn has announced

const $ = id => document.getElementById(id);
const esc = s => String(s == null ? '' : s).replace(/[&<>"]/g, ch => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[ch]));
function hash(str) { let h = 2166136261; for (let i = 0; i < str.length; i++) { h ^= str.charCodeAt(i); h = Math.imul(h, 16777619); } return h >>> 0; }
function rng(seed) { return () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
const rand = rng(1600);                                            // the crowd is the same every load
async function getJSON(url, opt) { const r = await fetch(url, opt); if (!r.ok) throw new Error(url + ' ' + r.status); return r.json(); }
const snapB = v => Math.max(B, Math.round(v / B) * B);             // a height in whole blocks

/* ---------------------------------------------------------------- the scene */
const renderer = new THREE.WebGLRenderer({ antialias: true, preserveDrawingBuffer: !!SHOT });
renderer.setPixelRatio(parseFloat(Q.get('px')) || Math.min(2, window.devicePixelRatio || 1));
renderer.shadowMap.enabled = true;
renderer.shadowMap.type = Q.get('soft') === '1' ? THREE.PCFSoftShadowMap : THREE.PCFShadowMap;   // a sharp edge, softened by light.shadows.radius alone (?soft=1: the old blur)
$('stage').appendChild(renderer.domElement);
const scene = new THREE.Scene();
const camera = new THREE.PerspectiveCamera(35, 1, 0.3, 3000);
const controls = new OrbitControls(camera, renderer.domElement);
controls.enableDamping = true;
controls.maxPolarAngle = Math.PI * 0.46;                           // never under the ground
controls.minDistance = 3; controls.maxDistance = 420;
const sun = new THREE.DirectionalLight(0xffffff, 2.2);
const hemi = new THREE.HemisphereLight(0xffffff, 0x8a7350, 1.1);
scene.add(sun, sun.target, hemi);

let SW = window.innerWidth, SH = window.innerHeight;
function resize() {
  const w = SW = $('stageWrap').clientWidth || window.innerWidth, h = SH = $('stageWrap').clientHeight || window.innerHeight;   // the picture's own box, not the window: the bar, the panel and the ticker take their share
  renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);

/* ---------------------------------------------------------------- the map */
let TG = null, groundJit = null;                                   // the tile code of every picture tile, worked out once a map (the ground asks for each many times); each tile's own small change of shade
function tileAt(c, r) { return TG && c >= 0 && r >= 0 && c < COLS && r < ROWS ? TG[(r | 0) * COLS + (c | 0)] : tileSlow(c, r); }
function tileGrid() { TG = null; const it = tileMaker(); while (!it.next().done); }
function* tileMaker() {                                              // the tile grid and the walk grid, made aside and put in place whole at the end, yielding wherever the work has taken scale.redraw_ms (plan C3: 14 to 22 ms in one frame at every 1586 turn)
  const slice = VOX.scale.redraw_ms || 10; let tY = performance.now(); const N = COLS * ROWS;
  const g = new Uint8Array(N);
  for (let r = 0; r < ROWS; r++) { if (due()) { yield; tY = performance.now(); } for (let c = 0; c < COLS; c++) g[r * COLS + c] = tileSlow(c, r); }
  const w = new Uint8Array(N);
  for (let i = 0; i < N; i++) { if ((i & 16383) === 16383 && due()) { yield; tY = performance.now(); } w[i] = WALKABLE.has(g[i]) ? 1 : 0; }
  for (const p of MAP.placements || []) {                          // a building on a walkable tile blocks it
    if (p.walk) continue;
    for (let j = 0; j < p.d; j++) for (let i = 0; i < p.w; i++) {
      const c = p.c + i, r = p.r + j;
      if (c >= 0 && r >= 0 && c < COLS && r < ROWS) w[r * COLS + c] = 0;
    }
  }
  const list = []; for (let i = 0; i < N; i++) if (w[i]) list.push(i);
  TG = g; walk = w; walkList = list;
  function due() { return performance.now() - tY > slice; }
  if (!groundJit || groundJit.length !== COLS * ROWS) { groundJit = new Int8Array(COLS * ROWS); for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) groundJit[r * COLS + c] = (hash(c + ':' + r) % 7) - 3; }
}
function tileSlow(c, r) {                                          // tile code of a picture tile (as /spectate)
  const sc = (c / VS) | 0, sr = (r / VS) | 0;
  let t = MAP.tiles[sr * SIM_COLS + sc];
  for (const w of MAP.sea || []) if (sc >= w.c && sc < w.c + w.w && sr >= w.r && sr < w.r + w.h) t = T.WATER;
  if (!PLAN && t === T.WALL && !(sc === 0 || sr === 0 || sc === SIM_COLS - 1 || sr === SIM_ROWS - 1)) return T.STREET;
  return t;
}
function zoneAt(c, r) {
  const sc = Math.min(SIM_COLS - 1, Math.max(0, (c / VS) | 0)), sr = Math.min(SIM_ROWS - 1, Math.max(0, (r / VS) | 0));
  return (MAP.zones || [])[sr * SIM_COLS + sc] || 'default';
}
function snapWalk(p) {
  if (p[0] >= 0 && p[1] >= 0 && p[0] < COLS && p[1] < ROWS && walk[p[1] * COLS + p[0]]) return p;
  for (let rad = 1; rad <= 16; rad++) for (let j = -rad; j <= rad; j++) for (let i = -rad; i <= rad; i++) {
    if (Math.max(Math.abs(i), Math.abs(j)) !== rad) continue;
    const c = p[0] + i, r = p[1] + j;
    if (c >= 0 && r >= 0 && c < COLS && r < ROWS && walk[r * COLS + c]) return [c, r];
  }
  return p;
}
function vis(p, salt) { return snapWalk([p[0] * VS + (salt % VS), p[1] * VS + ((salt >> 3) % VS)]); }
let fpPrev = null, fpQ = null, fpMark = null, fpGen = 0;
function findPath(from, to, salt) {                                // breadth-first over the picture grid, as /spectate
  from = snapWalk(from); to = snapWalk(to);
  const s = from[1] * COLS + from[0], g = to[1] * COLS + to[0];
  if (s === g) return [to];
  if (!walk[s] || !walk[g]) return [];
  const N = COLS * ROWS;
  if (!fpPrev || fpPrev.length !== N) { fpPrev = new Int32Array(N); fpQ = new Int32Array(N); fpMark = new Uint32Array(N); fpGen = 0; }
  const prev = fpPrev, q = fpQ, mark = fpMark, gen = ++fpGen; let qh = 0, qt = 0;
  q[qt++] = s; prev[s] = s; mark[s] = gen;
  const rot = (salt || 0) % 4;
  while (qh < qt) {
    const cur = q[qh++];
    if (cur === g) break;
    const cc = cur % COLS, cr = (cur / COLS) | 0;
    for (let k = 0; k < 4; k++) {
      const d = DIRS4[(k + rot) % 4], nc = cc + d[0], nr = cr + d[1];
      if (nc < 0 || nr < 0 || nc >= COLS || nr >= ROWS) continue;
      const n = nr * COLS + nc;
      if (!walk[n] || mark[n] === gen) continue;
      mark[n] = gen; prev[n] = cur; q[qt++] = n;
    }
  }
  if (mark[g] !== gen) return [];
  const path = [];
  for (let cur = g; cur !== s; cur = prev[cur]) path.push([cur % COLS, (cur / COLS) | 0]);
  return path.reverse();
}

/* ---------------------------------------------------------------- the city as boxes */
const boxes = [];                                                  // [x0, y0, z0, x1, y1, z1, colour, jitter]
const box = (x0, y0, z0, x1, y1, z1, col, jit = 0) => boxes.push([x0, y0, z0, x1, y1, z1, col, jit]);
/* Cloud shadows (the 2D view's, docs/view/FX_PLAN.md stage 1): a few soft clouds cross the town with the wind and darken
   what lies under them. Every material that takes the light is given the same small piece of shader, which looks up
   one drifting map by the place in the world, so ground, buildings, trees and people darken together. */
const cloudU = { uCloudMap: { value: null }, uCloudOff: { value: new THREE.Vector2() }, uCloudK: { value: 0 }, uCloudScale: { value: 1 / 220 } };
function clouded(mat) {
  mat.onBeforeCompile = sh => {
    Object.assign(sh.uniforms, cloudU);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec2 vCloudXZ;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 cw = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\ncw = instanceMatrix * cw;\n#endif\ncw = modelMatrix * cw; vCloudXZ = cw.xz; }');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uCloudMap; uniform vec2 uCloudOff; uniform float uCloudK; uniform float uCloudScale; varying vec2 vCloudXZ;')
      .replace('#include <fog_fragment>', 'gl_FragColor.rgb *= 1.0 - uCloudK * texture2D(uCloudMap, vCloudXZ * uCloudScale + uCloudOff).r;\n#include <fog_fragment>');   // before the haze, so far shadows fade into it
  };
  return mat;
}
/* Wet (docs/view/VISTA_PLAN.md, B7): under rain what faces the sky goes darker, roofs most, the street less, and dries
   slowly after the squall (weather.wet). One shared figure, WET (0..1), follows RAIN up quickly and down slowly; each
   material says how much it takes (uWetK). Kept inside the other pieces of shader, so the programs keep their keys. */
const wetU = { uWet: { value: 0 } };
function wetted(mat, k) {
  const before = mat.onBeforeCompile, own = { uWetK: { value: k } };
  mat.onBeforeCompile = sh => {
    if (before) before(sh);
    Object.assign(sh.uniforms, wetU, own);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying float vWetUp;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 ww = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\nww = instanceMatrix * ww;\n#endif\nww = modelMatrix * ww; vWetUp = step(0.5, objectNormal.y) * step(-0.05, ww.y); }');   // a face to the sky, not the sea's
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uWet; uniform float uWetK; varying float vWetUp;')
      .replace('#include <fog_fragment>', 'gl_FragColor.rgb *= 1.0 - uWet * uWetK * vWetUp;\n#include <fog_fragment>');
  };
  return mat;
}
function cloudMap() {                                               // a few heaps of soft puffs on black, made to repeat at its edges; few, so most of the town is in sun (Daniel, 2026-12-07: "clouds are too much")
  const Cl = (VOX.weather || {}).clouds || {}, n = 256, cv = document.createElement('canvas'); cv.width = cv.height = n;
  const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, n, n);
  let seed = 7; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;
  for (let i = 0; i < (Cl.count || 4); i++) {
    const cx = rnd() * n, cy = rnd() * n;
    for (let j = 0; j < 6; j++) {
      const px = cx + (rnd() - 0.5) * 60, py = cy + (rnd() - 0.5) * 30, r = 18 + rnd() * 20;
      for (const ox of [-n, 0, n]) for (const oy of [-n, 0, n]) {
        const gr = g.createRadialGradient(px + ox, py + oy, 0, px + ox, py + oy, r);
        gr.addColorStop(0, 'rgba(255,255,255,.55)'); gr.addColorStop(1, 'rgba(255,255,255,0)');
        g.fillStyle = gr; g.fillRect(px + ox - r, py + oy - r, 2 * r, 2 * r);
      }
    }
  }
  const t = new THREE.CanvasTexture(cv); t.wrapS = t.wrapT = THREE.RepeatWrapping; return t;
}
function updateClouds(dt) {
  const Cl = (VOX.weather || {}).clouds || {};
  if (!cloudU.uCloudMap.value) { cloudU.uCloudMap.value = cloudMap(); cloudU.uCloudScale.value = 1 / (Cl.span || 220); }
  const on = SHOT ? Q.get('clouds') === '1' : fxOn('clouds');   // a fixed shot has none unless asked, so pictures compare
  cloudU.uCloudK.value = on ? (Cl.strength == null ? 0.3 : Cl.strength) * (1 - RAIN) * (1 - 0.7 * NIGHT) : 0;   // under a squall the whole sky is grey: no cloud stands out
  if (!SHOT) cloudU.uCloudOff.value.x -= dt * ((Cl.speed == null ? 1.2 : Cl.speed) + (Cl.speed_wind == null ? 4 : Cl.speed_wind) * WIND) / (Cl.span || 220);
}
const dynBoxes = [], movers = [];                                    // what moves: the boxes of ships and trees, and for each thing its run of boxes [kind, first, count, salt, top]
const lamps = [];                                                  // what glows at night: [x0, y0, z0, x1, y1, z1, salt, torch]; filled as the city is built
const lamp = (x0, y0, z0, x1, y1, z1, salt, torch, face) => lamps.push([x0, y0, z0, x1, y1, z1, salt, torch ? 1 : 0, face || 0]);   // face: the wall a window is in (0 the street front, 'z0' the back, 'x0', 'x1' the ends), so its light falls outside it

function ruleFor(id) {
  for (const rule of (VOX.kinds && VOX.kinds.rules) || []) if (rule.prefix.some(pre => id.startsWith(pre))) return rule;
  return { roof: 'tile', body: 'lime' };
}
function bodyColour(rule, p) {
  if (rule.body === 'stone') return VOX.stone;
  if (rule.body !== 'lime') return rule.body;
  const pal = VOX.walls[zoneAt(p.c + p.w / 2, p.r + p.d / 2)] || VOX.walls.default;
  return pal[hash(p.c + ',' + p.r) % pal.length];
}
function heightOf(p, sp) {                                         // read from the 2D sprite (voxels.json 'scale')
  const S = VOX.scale, fp = sp.footprint || [p.w, p.d];
  const px = sp.h - (fp[0] + fp[1]) * 16;
  return snapB(Math.max(S.min_height, px / S.px_per_unit) * (p.scale || 1));
}

/* The ground is most of the city's blocks (173,250 of about 186,000 on the real map), and of each only the top can be
   seen, and a side where the next tile is lower. So it is one mesh of those faces alone, not a box a tile
   (docs/view/VISTA_3D_PLAN.md, section 13: the whole boxes were about 20 ms of a 24 ms frame). */
let groundMesh = null, groundPrev = null;                         // what the ground was last built from: each tile's height and colour
const GROUND_FLOOR = -0.5;                                         // how far down the map's own edge goes
const GROUND_RECT = parseInt(Q.get('rect') || '16', 10) || 16;   // ?rect=n: the largest face of the ground, in tiles a side (unbounded, the near views differed more from the tile-a-face ground: 0.09% of pixels against 0.02%)
const groundTintU = { uTint: { value: null }, uTintInv: { value: new THREE.Vector2(1, 1) } };
/* The ground's colour, a tile at a time, read from a picture of one texel a tile by where the face is: a side, the tile it
   belongs to, just inside; every face a hair in from its edges (aOut: which way each corner lies from the face's
   middle), and at the face's own samples (centroid). With antialiasing a pixel on an edge is shaded at its middle,
   which can lie past the face: it read the tile across the edge, and the shore was dotted with sea. */
function tinted(mat) {
  const before = mat.onBeforeCompile;
  mat.onBeforeCompile = sh => {
    if (before) before(sh);
    Object.assign(sh.uniforms, groundTintU);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\ncentroid varying vec2 vTintXZ; attribute vec3 aOut;')
      .replace('#include <project_vertex>', '#include <project_vertex>\nvTintXZ = (modelMatrix * vec4(transformed - aOut * 0.002, 1.0)).xz - objectNormal.xz * 0.01;');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uTint; uniform vec2 uTintInv; centroid varying vec2 vTintXZ;')
      .replace('#include <color_fragment>', '#include <color_fragment>\ndiffuseColor.rgb *= texture2D(uTint, (floor(vTintXZ) + 0.5) * uTintInv).rgb;');
  };
  return mat;
}
/* Darkened corners (the approved concept has them; plan, the rest of the light): where a wall meets the ground the
   light is shut in, so the foot of the wall and the ground beside it are a little darker. Not worked out from the
   picture on the screen, which costs a pass a frame: the ground looks up one small map of where things stand, drawn
   once and blurred, and a wall darkens toward its own foot by its height above the ground. Strengths and sizes are
   light.corners in studio/voxels.json; ?corners=0 turns it off. */
const CORN = fxOn('corners');
const cornU = { uCornMap: { value: null }, uCornInv: { value: new THREE.Vector2(1, 1) }, uCornH: { value: 0.6 } }, cornMats = [];
/* Block grain (Daniel, 2026-12-21, approved: "concept cathedral really beautiful but on 3D looking bland"): on stone,
   coral and trim only, every stone of a face a shade lighter or darker than its neighbours, from its place, as the
   concept pictures paint stone; lime-washed walls, roofs and wood stay flat, as the city concept has them. The stones are
   two blocks long and one high, each course set over the joints of the one below (a running bond: square cells read as
   mottle, QA 2026-12-21). No new boxes: each box carries how much grain its colour takes (an attribute: light.grain.colours
   all of it, light.grain.soft.colours soft.amount of it), the shader does the rest. light.grain.amount is how far a stone
   may stray; ?grain=N overrides it, ?grain=0 turns it off. */
const GRAIN = Q.get('grain') != null ? (parseFloat(Q.get('grain')) || 0) : null;   // null: the data's amount, read once the data is in
const grainAmount = () => GRAIN != null ? GRAIN : (((VOX.light || {}).grain || {}).amount || 0);
let grainMap = null;
function grainOf(col) {                                              // 0 to 255: how much of the grain a colour takes
  if (!grainMap) {
    const G = (VOX.light || {}).grain || {}, S = G.soft || {}, at = path => path.split('.').reduce((o, k) => (o || {})[k], VOX), full = G.amount || 1;
    const hexes = list => (list || []).map(at).filter(c => typeof c === 'string').map(c => c.toLowerCase());
    grainMap = new Map(hexes(G.colours).map(c => [c, 255]));
    for (const c of hexes(S.colours)) grainMap.set(c, Math.round(255 * Math.min(1, (S.amount || 0) / full)));
  }
  return typeof col === 'string' ? grainMap.get(col.toLowerCase()) || 0 : 0;
}
function grained(mat) {
  const amount = grainAmount();
  if (!amount) return mat;
  const before = mat.onBeforeCompile;
  mat.onBeforeCompile = sh => {
    if (before) before(sh);
    sh.uniforms.uGrain = { value: amount }; sh.uniforms.uGrainB = { value: B };
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nattribute float grain; varying vec3 vGrainP; varying vec3 vGrainN; varying float vGrainK;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 gw = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\ngw = instanceMatrix * gw;\n#endif\ngw = modelMatrix * gw; vGrainP = gw.xyz; vGrainN = objectNormal; vGrainK = grain; }');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform float uGrain; uniform float uGrainB; varying vec3 vGrainP; varying vec3 vGrainN; varying float vGrainK;')
      .replace('#include <color_fragment>', '#include <color_fragment>\nif (vGrainK > 0.004) { vec3 q = (vGrainP - normalize(vGrainN) * 0.002) / uGrainB + 0.0005; float row = floor(q.y); vec3 gm = normalize(vGrainN); vec2 gq = q.xz; if (abs(gm.y) < 0.5 && max(abs(gm.x), abs(gm.z)) < 0.999) gq = vec2(dot(q.xz, vec2(-gm.z, gm.x)), 0.5); vec2 h = floor((gq + mod(row, 2.0)) * 0.5); vec3 p3 = fract(vec3(h.x, row, h.y) * 0.1031); p3 += dot(p3, p3.yzx + 33.33); float gn = fract((p3.x + p3.y) * p3.z); diffuseColor.rgb *= 1.0 + (gn - 0.5) * 2.0 * uGrain * vGrainK; }');
  };
  return mat;
}
function cornered(mat, part) {                                      // part: 'ground' (looks up the map) or 'wall' (darkens toward its foot)
  if (!CORN) return mat;
  const before = mat.onBeforeCompile, own = { uCornGround: { value: 0 }, uCornWall: { value: 0 } };
  for (let i = cornMats.length - 1; i >= 0; i--) if (cornMats[i][1] === part) cornMats.splice(i, 1);   // one material a part: a rebuilt mesh's takes the old one's place
  cornMats.push([own, part]);
  mat.onBeforeCompile = sh => {
    if (before) before(sh);
    Object.assign(sh.uniforms, cornU, own);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vCorn; varying float vCornN;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 kw = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\nkw = instanceMatrix * kw;\n#endif\nkw = modelMatrix * kw; vCorn = kw.xyz; vCornN = objectNormal.y; }');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uCornMap; uniform vec2 uCornInv; uniform float uCornH; uniform float uCornGround; uniform float uCornWall; varying vec3 vCorn; varying float vCornN;')
      .replace('#include <fog_fragment>', '{ float cg = step(0.5, vCornN) * step(vCorn.y, 0.3) * uCornGround * smoothstep(0.0, 0.7, texture2D(uCornMap, vCorn.xz * uCornInv).r);\n  float cw = (1.0 - step(0.5, abs(vCornN))) * step(-0.01, vCorn.y) * uCornWall * (1.0 - smoothstep(0.0, uCornH, vCorn.y));\n  gl_FragColor.rgb *= 1.0 - max(cg, cw); }\n#include <fog_fragment>');
  };
  return mat;
}
function buildCornerMap() { cornerUse(cornerMake()); }
function cornerMake() {                                             // where things stand on the ground, white on black, blurred: its grey edge is the dark the ground takes beside a wall
  if (!CORN) return null;
  const C = (VOX.light || {}).corners || {}, px = C.px || 4, reach = C.reach == null ? 0.6 : C.reach;
  const cv = document.createElement('canvas'); cv.width = COLS * px; cv.height = ROWS * px;
  const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, cv.width, cv.height); g.fillStyle = '#fff';
  for (const b of boxes.concat(dynBoxes)) if (b[1] >= -0.01 && b[1] <= B / 2 && b[4] - b[1] >= B * 0.99) g.fillRect(b[0] * px, b[2] * px, (b[3] - b[0]) * px, (b[5] - b[2]) * px);   // what stands on the ground and is at least a block high (a tree's trunk too; a ship floats lower and is left out)
  let out = cv;
  if ('filter' in g) { out = document.createElement('canvas'); out.width = cv.width; out.height = cv.height; const o = out.getContext('2d'); o.filter = `blur(${(reach * px / 2).toFixed(2)}px)`; o.drawImage(cv, 0, 0); }
  const tx = new THREE.CanvasTexture(out); tx.flipY = false; tx.minFilter = tx.magFilter = THREE.LinearFilter; tx.generateMipmaps = false;
  return tx;
}
function cornerUse(tx) {                                            // the corner map made by cornerMake, in place of the old one
  if (!tx) return;
  const C = (VOX.light || {}).corners || {};
  if (cornU.uCornMap.value) cornU.uCornMap.value.dispose();
  cornU.uCornMap.value = tx; cornU.uCornInv.value.set(1 / COLS, 1 / ROWS); cornU.uCornH.value = C.wall_height == null ? 0.6 : C.wall_height;
  for (const [own, part] of cornMats) { own.uCornGround.value = part === 'ground' ? (C.ground == null ? 0.3 : C.ground) : 0; own.uCornWall.value = part === 'wall' ? (C.wall == null ? 0.25 : C.wall) : 0; }
}
/* The sea's edge (plan, after the light): shallows, foam and a swell, all in the water's own shading. One small map
   of where the land lies, drawn when the ground is built and blurred, tells the water how near the shore it is. Near
   it the water takes the shallows' colour, tile by tile; right against it a line of foam, block by block, comes and
   goes; and over all the water slow bands of lighter and darker tiles travel. Colours, sizes and speeds are
   weather.sea in studio/voxels.json; ?sea=0 turns it off. A fixed shot holds the time still, so pictures compare. */
const SEA = fxOn('sea');
const seaU = { uSeaMap: { value: null }, uSeaInv: { value: new THREE.Vector2(1, 1) }, uSeaT: { value: 0 }, uSeaShallow: { value: new THREE.Vector3(1, 1, 1) }, uSeaFoam: { value: new THREE.Vector4(1, 1, 1, 0) },
  uSeaBand: { value: new THREE.Vector3(0.4, 0.05, 0.9) }, uSeaSwell: { value: new THREE.Vector4(1, 0, 0, 0) }, uSeaBlock: { value: 4 } };
function seaed(mat, flat) {                                         // flat: the plain sea beyond the map, which has no sides
  if (!SEA) return mat;
  const before = mat.onBeforeCompile, own = { uSeaFlat: { value: flat ? 1 : 0 } };
  mat.onBeforeCompile = sh => {
    if (before) before(sh);
    Object.assign(sh.uniforms, seaU, own);
    sh.vertexShader = sh.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vSea; varying float vSeaN;')
      .replace('#include <project_vertex>', '#include <project_vertex>\n{ vec4 sw = vec4(transformed, 1.0);\n#ifdef USE_INSTANCING\nsw = instanceMatrix * sw;\n#endif\nsw = modelMatrix * sw; vSea = sw.xyz; vSeaN = objectNormal.y; }');
    sh.fragmentShader = sh.fragmentShader.replace('#include <common>', '#include <common>\nuniform sampler2D uSeaMap; uniform vec2 uSeaInv; uniform float uSeaT; uniform vec3 uSeaShallow; uniform vec4 uSeaFoam; uniform vec3 uSeaBand; uniform vec4 uSeaSwell; uniform float uSeaBlock; uniform float uSeaFlat; varying vec3 vSea; varying float vSeaN;')
      .replace('#include <fog_fragment>', `if (vSea.y < -0.1 && max(uSeaFlat, vSeaN) > 0.5) {
  vec2 tile = floor(vSea.xz), blk = floor(vSea.xz * uSeaBlock) / uSeaBlock;
  vec2 st = (tile + 0.5) * uSeaInv;
  float inMap = step(0.0, st.x) * step(st.x, 1.0) * step(0.0, st.y) * step(st.y, 1.0);   // beyond the map there is no shore: without this the map's last row is read again and again, and where land reaches the map's edge the whole sea beyond it turned to foam (studio QA, 2026-12-17)
  float near = inMap * texture2D(uSeaMap, st).r;                       // how near the shore, by the tile
  vec3 deep = gl_FragColor.rgb;
  gl_FragColor.rgb *= mix(vec3(1.0), uSeaShallow, smoothstep(0.0, 0.4, near));
  gl_FragColor.rgb *= 1.0 + uSeaSwell.w * (0.65 * sin(dot(tile, uSeaSwell.xy) - uSeaT * uSeaSwell.z) + 0.35 * sin(dot(tile, vec2(-uSeaSwell.y, uSeaSwell.x) * 1.7 + uSeaSwell.xy * 0.6) - uSeaT * uSeaSwell.z * 1.3));   // two trains of bands across each other, so the sea is not ruled in stripes
  float nb = inMap * texture2D(uSeaMap, (blk + 0.5 / uSeaBlock) * uSeaInv).r;              // and by the block, for the foam
  float edge = uSeaBand.x + uSeaBand.y * sin(uSeaT * uSeaBand.z + dot(tile, vec2(0.37, 0.29)) + 0.8 * fract(sin(dot(tile, vec2(12.9898, 78.233))) * 43758.5453));   // a wave that runs along the shore, each tile a little out of step
  gl_FragColor.rgb = mix(gl_FragColor.rgb, min(vec3(1.0), deep * uSeaFoam.rgb), uSeaFoam.a * step(edge, nb));
}
#include <fog_fragment>`);
  };
  return mat;
}
function buildSeaMap(tops) {                                        // the land white on black, blurred: its grey is how near the shore a piece of water is
  if (!SEA) return;
  const S = (VOX.weather || {}).sea || {}, px = 2, reach = S.shallow_reach == null ? 4 : S.shallow_reach, sig = reach / 2;
  const cv = document.createElement('canvas'); cv.width = COLS * px; cv.height = ROWS * px;
  const g = cv.getContext('2d'); g.fillStyle = '#000'; g.fillRect(0, 0, cv.width, cv.height); g.fillStyle = '#fff';
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) if (tops[r * COLS + c] >= 0) g.fillRect(c * px, r * px, px, px);
  let out = cv;
  if ('filter' in g) { out = document.createElement('canvas'); out.width = cv.width; out.height = cv.height; const o = out.getContext('2d'); o.filter = `blur(${(sig * px).toFixed(2)}px)`; o.drawImage(cv, 0, 0); }
  if (seaU.uSeaMap.value) seaU.uSeaMap.value.dispose();
  const tx = new THREE.CanvasTexture(out); tx.flipY = false; tx.minFilter = tx.magFilter = THREE.LinearFilter; tx.generateMipmaps = false;
  seaU.uSeaMap.value = tx; seaU.uSeaInv.value.set(1 / COLS, 1 / ROWS); seaU.uSeaBlock.value = 1 / B;
  const rgb = h => { const n = parseInt(h.slice(1), 16); return [(n >> 16 & 255) / 255, (n >> 8 & 255) / 255, (n & 255) / 255]; };   // as written, not made linear: the picture is already in the screen's own values where the water is tinted
  const deep = rgb((VOX.ground['0'] || ['#2f7fa8'])[0]), ratio = h => rgb(h).map((v, i) => v / Math.max(0.02, deep[i]));
  seaU.uSeaShallow.value.set(...ratio(S.shallow || '#4fa3b5'));
  seaU.uSeaFoam.value.set(...ratio(S.foam || '#eef6f4'), S.foam_opacity == null ? 0.8 : S.foam_opacity);
  const erfc = x => { const t = 1 / (1 + 0.3275911 * x); return t * (0.254829592 + t * (-0.284496736 + t * (1.421413741 + t * (-1.453152027 + t * 1.061405429)))) * Math.exp(-x * x); };
  const nearAt = d => 0.5 * erfc(d / (sig * Math.SQRT2));           // the map's grey at d tiles from a straight shore
  const hi = nearAt(0.05), lo = nearAt(S.foam_width == null ? 0.75 : S.foam_width);
  seaU.uSeaBand.value.set((hi + lo) / 2, (hi - lo) / 2, S.foam_beat == null ? 0.9 : S.foam_beat);   // the foam's edge swings between the shore and foam_width out, foam_beat times a second (in radians)
  const sd = S.swell_dir || [1, 0.4], sl = Math.hypot(sd[0], sd[1]) || 1, k = 6.2832 / (S.swell_length || 9);
  seaU.uSeaSwell.value.set(sd[0] / sl * k, sd[1] / sl * k, (S.swell_speed == null ? 0.6 : S.swell_speed) * k, S.swell == null ? 0.06 : S.swell);
}
function buildGround() { const it = groundMaker(); while (!it.next().done); }
function* groundMaker() {                                            // yields wherever its work has taken scale.redraw_ms (plan C3: 25 to 32 ms in one frame at every 1586 turn, most turns to find that no tile changed); nothing is written before the last step
  const slice = VOX.scale.redraw_ms || 10; let tY = performance.now(); const due = () => performance.now() - tY > slice;
  const tg0 = performance.now(), G = VOX.ground, tops = new Float32Array(COLS * ROWS), cols = new Array(COLS * ROWS);
  const GT = []; for (const k in G) if (/^\d+$/.test(k)) GT[+k] = G[k];   // the tile codes' entries, by number (String(t) at every tile was most of this loop)
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const t = tileAt(c, r), g = GT[t] || ['#8f8f8f', 0];
    tops[r * COLS + c] = (t === T.WALL && !MAP.wall_art) ? 6 * B : g[1] * B;   // no wall art: the simulation's wall as raised stone
    cols[r * COLS + c] = g[0];
  }
  if (due()) { yield; tY = performance.now(); }
  const openTile = t => (G.open_tiles || [1, 4, 6, 7]).includes(t);   // street, dock, plaza, market
  const covered = new Uint8Array(COLS * ROWS), isOpen = p => { const sp = SPR[p.sprite], sh = sp && ruleFor(p.sprite).shape; return !!sp && sp.kind !== 'people' && p.w <= 2 && p.d <= 2 && (G.open_shapes || []).includes(sh || (/objects/.test(sp.kind || '') ? 'prop' : '')); };
  const over = (p, fn) => { for (let r = Math.max(0, Math.floor(p.r)); r < Math.min(ROWS, Math.ceil(p.r + p.d)); r++) for (let c = Math.max(0, Math.floor(p.c)); c < Math.min(COLS, Math.ceil(p.c + p.w)); c++) fn(c, r); };
  for (const p of MAP.placements || []) if (!isOpen(p)) over(p, (c, r) => { covered[r * COLS + c] = 1; });
  if (due()) { yield; tY = performance.now(); }
  for (const p of MAP.placements || []) {                           // a small thing in the open (a stall, a tree, a heap of sacks) stands on the ground around it, not on a building's dark plot; so does the bare plot beside it, a few tiles out
    if (!isOpen(p)) continue;
    let ring = 0, free = 0;                                         // only where it stands in the open: most of the ground round it is street or square. A tree in a block's yard keeps the block's ground (studio QA, 2026-12-16: the first rule bit notches out of every block)
    for (let r = Math.floor(p.r) - 1; r <= Math.ceil(p.r + p.d); r++) for (let c = Math.floor(p.c) - 1; c <= Math.ceil(p.c + p.w); c++) {
      if (c >= Math.floor(p.c) && c < Math.ceil(p.c + p.w) && r >= Math.floor(p.r) && r < Math.ceil(p.r + p.d)) continue;
      if (c < 0 || r < 0 || c >= COLS || r >= ROWS) continue;
      ring++; if (openTile(tileAt(c, r))) free++;
    }
    if (free * 2 <= ring) continue;
    const todo = [], seen = new Set(); over(p, (c, r) => { todo.push([c, r]); seen.add(r * COLS + c); });
    for (let k = 0; k < todo.length && k < 10; k++) {
      const [c, r] = todo[k]; if (tileAt(c, r) !== T.BUILDING) continue;
      let found = null;
      for (let d = 1; d <= 5 && !found; d++) for (const [dc, dr] of [[-d, 0], [d, 0], [0, -d], [0, d], [-d, -d], [d, d], [-d, d], [d, -d]]) {
        const cc = c + dc, rr = r + dr; if (cc < 0 || rr < 0 || cc >= COLS || rr >= ROWS) continue;
        const t = tileAt(cc, rr); if (openTile(t)) { found = G[String(t)]; break; }
      }
      if (found) cols[r * COLS + c] = found[0];
      for (const [dc, dr] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) { const cc = c + dc, rr = r + dr, i = rr * COLS + cc; if (cc >= 0 && rr >= 0 && cc < COLS && rr < ROWS && !seen.has(i) && !covered[i] && tileAt(cc, rr) === T.BUILDING) { seen.add(i); todo.push([cc, rr]); } }
    }
  }
  {                                                                 // an island of bare plot in the open (a patch of a few tiles with nothing built on it and street or square all round) is open ground too
    const done = new Uint8Array(COLS * ROWS), N4 = [[1, 0], [-1, 0], [0, 1], [0, -1]], max = G.open_island || 8;
    if (due()) { yield; tY = performance.now(); }
    for (let r0 = 0; r0 < ROWS; r0++) { if (due()) { yield; tY = performance.now(); } for (let c0 = 0; c0 < COLS; c0++) {
      const i0 = r0 * COLS + c0; if (done[i0] || covered[i0] || tileAt(c0, r0) !== T.BUILDING) continue;
      const comp = [[c0, r0]]; done[i0] = 1; let island = true, found = null;
      for (let k = 0; k < comp.length; k++) for (const [dc, dr] of N4) {
        const cc = comp[k][0] + dc, rr = comp[k][1] + dr, i = rr * COLS + cc;
        if (cc < 0 || rr < 0 || cc >= COLS || rr >= ROWS) { island = false; continue; }
        const t = tileAt(cc, rr);
        if (t === T.BUILDING && !covered[i]) { if (!done[i]) { done[i] = 1; comp.push([cc, rr]); } }
        else if (openTile(t)) found = found || G[String(t)];
        else island = false;
      }
      if (island && found && comp.length <= max) for (const [c, r] of comp) cols[r * COLS + c] = found[0];
    } }
  }
  if (due()) { yield; tY = performance.now(); }
  const topAt = (c, r) => (c < 0 || r < 0 || c >= COLS || r >= ROWS) ? GROUND_FLOOR : tops[r * COLS + c];
  const col = new THREE.Color(), shades = new Map();
  const shadeOf = i => {                                            // a colour and its shade are worked out once, not once a tile (a redraw of the map froze the picture for half a second: studio QA, 2026-12-16)
    const jt = groundJit && groundJit.length === COLS * ROWS ? groundJit[i] : (hash((i % COLS) + ':' + ((i / COLS) | 0)) % 7) - 3, ck = cols[i] + jt;
    let sh = shades.get(ck);
    if (!sh) { col.set(cols[i]).offsetHSL(0, 0, jt * 0.012); sh = [Math.round(col.r * 255), Math.round(col.g * 255), Math.round(col.b * 255)]; shades.set(ck, sh); }
    return sh;
  };
  const N = COLS * ROWS, P = groundPrev, tg1 = performance.now(); let seaToo = true;
  const writeTint = (data, i) => { const sh = shadeOf(i); data[i * 4] = sh[0]; data[i * 4 + 1] = sh[1]; data[i * 4 + 2] = sh[2]; data[i * 4 + 3] = 255; };
  if (groundMesh && P && P.cols === COLS && P.rows === ROWS && !Q.has('fullground')) {   // a redraw of the same map: nothing to do if no tile changed its height or its colour (Daniel, 2026-12-16: only what changed). Otherwise the faces are made again: a face is one height and one colour
    let changed = 0, high = 0; for (let i = 0; i < N; i++) { if (tops[i] !== P.tops[i]) high++; if (tops[i] !== P.tops[i] || cols[i] !== P.tint[i]) changed++; }
    seaToo = high > 0;
    if (!changed) { window.__rebuild = Object.assign(window.__rebuild || {}, { tiles: 0 }); return; }
  }
  /* Plan C2: the ground was a quad a tile, and its sides a quad a tile: 179,000 quads on the real map, and the most
     costly thing in the whole-city view (it alone took the view from 77 frames a second to 41 on the laptop's own
     chip). Now the tops of a run of tiles at one height are one face, as large as it goes, and a side one face along
     a run at the same two heights; each tile keeps its own colour, which the shader reads from a picture of one
     texel a tile (tinted). Same picture, a few thousand faces. */
  let tx = groundTintU.uTint.value;
  if (!tx || tx.image.width !== COLS || tx.image.height !== ROWS) {
    if (tx) tx.dispose();
    tx = new THREE.DataTexture(new Uint8Array(N * 4), COLS, ROWS, THREE.RGBAFormat);
    tx.magFilter = tx.minFilter = THREE.NearestFilter; tx.generateMipmaps = false; tx.flipY = false; tx.colorSpace = THREE.NoColorSpace;   // the bytes as the vertex colours had them: linear, as written
    groundTintU.uTint.value = tx; groundTintU.uTintInv.value.set(1 / COLS, 1 / ROWS);
  }
  const fresh = !P || P.cols !== COLS || P.rows !== ROWS || tx.image.data !== P.data;   // a new picture: every texel; else the tiles whose colour changed
  for (let i = 0; i < N; i++) if (fresh || cols[i] !== P.tint[i]) writeTint(tx.image.data, i);
  tx.needsUpdate = true;
  const pos = [], nor = [], idx = [], out = [];
  const quad = (ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz, nx, ny, nz) => {   // corners anticlockwise, seen from outside
    const n = pos.length / 3;
    pos.push(ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz); nor.push(nx, ny, nz, nx, ny, nz, nx, ny, nz, nx, ny, nz);
    const mx = (ax + bx + cx + dx) / 4, mz = (az + bz + cz + dz) / 4, o = (v, m) => v > m + 1e-6 ? 127 : v < m - 1e-6 ? -127 : 0;   // which way each corner lies from the face's middle, in the ground's plane
    out.push(o(ax, mx), 0, o(az, mz), o(bx, mx), 0, o(bz, mz), o(cx, mx), 0, o(cz, mz), o(dx, mx), 0, o(dz, mz));
    idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
  };
  const done = new Uint8Array(N);                                    // the tops: a rectangle of tiles at one height, along the row as far as it goes, then down as far as the whole width goes
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const i = r * COLS + c; if (done[i]) continue;
    const y = tops[i], k0 = cols[i]; let w = 1, d = 1;              // one height and one colour: where two colours meet stays an edge of the mesh, which the antialiasing smooths (a colour read from the picture would step)
    while (c + w < COLS && w < GROUND_RECT && !done[i + w] && tops[i + w] === y && cols[i + w] === k0) w++;
    grow: while (r + d < ROWS && d < GROUND_RECT) { const o = (r + d) * COLS + c; for (let k = 0; k < w; k++) if (done[o + k] || tops[o + k] !== y || cols[o + k] !== k0) break grow; d++; }
    for (let j = 0; j < d; j++) done.fill(1, (r + j) * COLS + c, (r + j) * COLS + c + w);
    quad(c, y, r, c, y, r + d, c + w, y, r + d, c + w, y, r, 0, 127, 0);
  }
  let sy = 0, sn = 0, sk = null;                                     // the sides: where the next tile is lower, one face along a run of tiles with the same top, the same next top and the same colour
  const sideRuns = (outer, inner, at, emit) => {
    for (let a = 0; a < outer; a++) {
      let s = -1, ry = 0, rn = 0, rk = null;
      for (let b = 0; b <= inner; b++) {
        const has = b < inner && at(a, b);
        if (s >= 0 && (!has || sy !== ry || sn !== rn || sk !== rk || b - s >= GROUND_RECT)) { emit(a, s, b, ry, rn); s = -1; }
        if (has && s < 0) { s = b; ry = sy; rn = sn; rk = sk; }
      }
    }
  };
  sideRuns(COLS, ROWS, (c, r) => { sy = tops[r * COLS + c]; sk = cols[r * COLS + c]; sn = topAt(c + 1, r); return sn < sy; }, (c, r0, r1, y, n) => quad(c + 1, y, r0, c + 1, y, r1, c + 1, n, r1, c + 1, n, r0, 127, 0, 0));
  sideRuns(COLS, ROWS, (c, r) => { sy = tops[r * COLS + c]; sk = cols[r * COLS + c]; sn = topAt(c - 1, r); return sn < sy; }, (c, r0, r1, y, n) => quad(c, y, r1, c, y, r0, c, n, r0, c, n, r1, -127, 0, 0));
  sideRuns(ROWS, COLS, (r, c) => { sy = tops[r * COLS + c]; sk = cols[r * COLS + c]; sn = topAt(c, r + 1); return sn < sy; }, (r, c0, c1, y, n) => quad(c1, y, r + 1, c0, y, r + 1, c0, n, r + 1, c1, n, r + 1, 0, 0, 127));
  sideRuns(ROWS, COLS, (r, c) => { sy = tops[r * COLS + c]; sk = cols[r * COLS + c]; sn = topAt(c, r - 1); return sn < sy; }, (r, c0, c1, y, n) => quad(c0, y, r, c1, y, r, c1, n, r, c0, n, r, 0, 0, -127));
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(nor), 3, true));
  g.setAttribute('aOut', new THREE.BufferAttribute(new Int8Array(out), 3, true));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1));
  if (groundMesh) { groundMesh.geometry.dispose(); groundMesh.geometry = g; }   // the material stays: a new one was a new shader program to compile at every redraw (the 1586 layer's hitch)
  else {
    const mat = tinted(seaed(cornered(wetted(clouded(new THREE.MeshLambertMaterial()), (((VOX.weather || {}).wet || {}).ground) ?? 0.15), 'ground')));   // tinted outermost: clouded() starts the chain and keeps nothing before it
    mat.customProgramCacheKey = () => 'c16-ground';                  // its own program: three keys a program by the outermost piece of shader, which the sea's plane shares
    groundMesh = new THREE.Mesh(g, mat); groundMesh.castShadow = true; groundMesh.receiveShadow = true;
    scene.add(groundMesh);
  }
  const tsea = performance.now(); if (seaToo) buildSeaMap(tops);      // the shore's map, from the heights alone
  const seaMs = Math.round(performance.now() - tsea);
  groundPrev = { cols: COLS, rows: ROWS, tops, tint: cols, data: tx.image.data };
  window.__rebuild = Object.assign(window.__rebuild || {}, { tiles: -1, ground_faces: idx.length / 6, ground_prep: Math.round(tg1 - tg0), ground_made: Math.round(performance.now() - tg1) - seaMs, ground_sea: seaMs });   // -1: the ground's faces were made again
}

/* Kit leftovers (docs/view/VISTA_PLAN.md, B4; studio QA of step 2.4). Roofs met: two houses whose plots touch stood only
   2 x kit.inset apart, and from the city's camera the near roof ran into the far one. Now a house stands in by
   kit.shared_inset on a side its plot shares with another building, and by kit.inset on its street sides as
   before. And a ruin, a works or a burnt house took its family's colour and shape, not its building's: now it
   takes the wall colour the building on that plot has when sound (the same pick as the house kit's), so a street
   burnt in 1586 is the same street, and a house rebuilt comes back as it was; a burnt house keeps its wing. */
let plotOwn = null, plotIdx = 0;
function sideInsets(p, e) {                                          // [x0, z0, x1, z1]: how far in the house stands on each side
  const S = (VOX.kit || {}).shared_inset;
  if (!plotOwn || S == null || S <= e) return [e, e, e, e];
  const by = (c, r) => { if (c < 0 || r < 0 || c >= COLS || r >= ROWS) return false; const o = plotOwn[r * COLS + c]; return o && o !== plotIdx; };
  let x0 = false, x1 = false, z0 = false, z1 = false;
  for (let r = p.r; r < p.r + p.d; r++) { x0 = x0 || by(p.c - 1, r); x1 = x1 || by(p.c + p.w, r); }
  for (let c = p.c; c < p.c + p.w; c++) { z0 = z0 || by(c, p.r - 1); z1 = z1 || by(c, p.r + p.d); }
  return [x0 ? S : e, z0 ? S : e, x1 ? S : e, z1 ? S : e];
}
function wasWall(p) {                                                // the wall colour of the building a ruin, works or burnt house was, sound
  if (!p.was) return null;
  const rule = ruleFor(p.was), spec = kitFor(p.was), walls = rule.body === 'lime' && spec.walls && ((VOX.kit || {}).palettes || {})[spec.walls];
  return walls ? walls[hash(p.was + ':' + p.c + ',' + p.r) % walls.length] : bodyColour(rule, p);
}
function buildHouse(p, sp, rule, H) {
  const K0 = VOX.kit || {}, wall = !!p.wall, e = wall ? 0 : (K0.inset == null ? 0.18 : K0.inset);   // a house stands in from its plot, so its eaves stay on it
  const [ex0, ez0, ex1, ez1] = wall || rule.roof === 'flat' || rule.roof === 'none' ? [e, e, e, e] : sideInsets(p, e);   // quays, forts and broken walls stay flush
  const x0 = p.c + ex0, x1 = p.c + p.w - ex1, z0 = p.r + ez0, z1 = p.r + p.d - ez1;
  const body = bodyColour(rule, p), jit = ((hash(p.sprite + p.c) % 5) - 2) * 0.015;
  if (rule.roof === 'none') {                                       // ruins and works: broken walls, no roof
    box(x0, 0, z0, x1, snapB(H * 0.35), z1, body, jit);
    box(x0, 0, z0, x0 + (x1 - x0) * 0.4, snapB(H * 0.7), z0 + (z1 - z0) * 0.35, body, jit - 0.03);
    return;
  }
  if (rule.roof === 'flat') {                                       // walls, forts, quays: a body and a parapet
    box(x0, 0, z0, x1, H, z1, body, jit);
    box(x0 - 0.04, H, z0 - 0.04, x1 + 0.04, H + B * 0.5, z1 + 0.04, VOX.roofs.stone, jit);
    if (wall) for (let x = x0; x < x1 - 0.01; x += 2 * B) box(x, H + B * 0.5, z1 - B, Math.min(x1, x + B), H + B * 1.25, z1, VOX.roofs.stone, jit);
    return;
  }
  const K = VOX.kit || {}, spec = kitFor(p.sprite), h = hash((p.was || p.sprite) + ':' + p.c + ',' + p.r);   // a burnt house: the pick its house had, so its roof shade and wing are its own
  const walls = rule.body === 'lime' && spec.walls && (K.palettes || {})[spec.walls], was = spec.scorched && wasWall(p);
  const wallCol = was ? sooted(was, (K.scorched || {}).soot == null ? 0.45 : K.scorched.soot) : walls ? walls[h % walls.length] : body;
  const alongX = p.w >= p.d, long = alongX ? x1 - x0 : z1 - z0;    // the ridge goes by the plot, so a side stood farther in does not turn it
  const tones = K0.roof_tones || [0], tone = tones[(h >>> 4) % tones.length];   // each roof a shade of its own, so a street of roofs does not read as one
  // a lower wing at one end of the long side (kit: 'wing' is the share of such houses that have one)
  let mx0 = x0, mx1 = x1, mz0 = z0, mz1 = z1, wingAt = '';
  const wing = p.was && spec.scorched ? kitFor(p.was).wing : spec.wing;   // a burnt house keeps its house's wing
  if (wing && long >= 1.5 && (h >>> 8) % 100 < wing * 100) {
    const cut = snapB(long * 0.36), far = (h >>> 16) & 1, Hw = snapB(H * 0.68); wingAt = alongX ? (far ? 'x1' : 'x0') : (far ? 'z0' : 'z1');
    let wx0 = x0, wx1 = x1, wz0 = z0, wz1 = z1;
    if (alongX) { if (far) { mx1 = x1 - cut; wx0 = mx1; } else { mx0 = x0 + cut; wx1 = mx0; } }
    else if (far) { mz0 = z0 + cut; wz1 = mz0; } else { mz1 = z1 - cut; wz0 = mz1; }
    // the wing's ridge runs with the house's, and its roof stops at the house wall
    roofed(wx0, wz0, wx1, wz1, Hw, rule.roof, wallCol, jit - 0.02, spec.scorched, { along: alongX, flush: alongX ? (far ? 'x0' : 'x1') : (far ? 'z1' : 'z0'), tone });
  }
  const Hb = roofed(mx0, mz0, mx1, mz1, H, rule.roof, wallCol, jit, spec.scorched, { along: alongX, tone });
  if (rule.body !== 'lime' && rule.body !== 'stone') return;       // huts and stalls: no door, window or balcony
  const W = K.wood || {}, cx = (mx0 + mx1) / 2, wide = mx1 - mx0, two = Hb >= 1.4;
  const front = (xa, ya, xb, yb, col, out) => box(xa, ya, mz1, xb, yb, mz1 + out, col);   // on the street face the camera sees
  // the door: plain, arched (a pale frame), great (tall and wide, framed) or wide (a shop's opening under an awning)
  const lime = rule.body === 'lime';                               // a stone landmark keeps a great door and nothing else until it has its own spec
  const D = (K.doors || {})[lime ? spec.door : 'great'] || { w: 2, h: 3 };
  const dw = Math.min(D.w * B, wide - 2 * B) / 2, yb = snapB(Hb * 0.55), dh = Math.min(D.h * B, two ? yb - B * 0.75 : snapB(Hb * 0.75));
  if (D.frame) front(cx - dw - B * 0.5, 0, cx + dw + B * 0.5, dh + B * 0.5, W.frame || '#e9dfc8', 0.02);
  front(cx - dw, 0, cx + dw, dh, W.door || '#4a3320', 0.04);
  if (D.awning) box(cx - dw - B, dh + B * 0.5, mz1, cx + dw + B, dh + B, mz1 + 3 * B, (K.cloth || ['#b8794a'])[h % (K.cloth || [0]).length]);
  // windows: a dark opening in a pale frame, beside the door and, on two storeys, above
  const frameCol = spec.scorched ? ((K.scorched || {}).frame || '#5a5148') : (W.frame || '#e9dfc8');
  const NL = (VOX.weather || {}).night || {}, lit = !spec.scorched && (!p.stage || p.stage === 'descuidada') && (h >>> 3) % 100 < (NL.lit_share == null ? 0.5 : NL.lit_share) * 100;   // someone is home in about half the houses; nobody in a ruin, a burnt house or a site
  const win = (x, y) => { front(x - B * 0.75, y - B * 0.25, x + B * 0.75, y + B * 1.75, frameCol, 0.02); front(x - B * 0.5, y, x + B * 0.5, y + B * 1.5, W.opening || '#3a2a1c', 0.04);
    if (lit) lamp(x - B * 0.5, y, mz1 + 0.04, x + B * 0.5, y + B * 1.5, mz1 + 0.05, h % 1000); };
  if (!lime) return;
  const n = Math.max(0, Math.min(spec.windows == null ? 1 : spec.windows, Math.floor((wide / 2 - dw - B) / (2 * B))));
  for (let k = 1; k <= n; k++) { const off = dw + k * 2 * B - B * 0.25; win(cx - off, B * 1.5); win(cx + off, B * 1.5); }
  if (two) {
    const bal = (D.awning || wide < 5 * B) ? 'none' : (spec.balcony || 'none');   // no balcony over a shop's awning, or on a narrow front
    if (bal === 'none') {
      const up = Math.max(1, Math.min(3, Math.floor(wide / (3 * B)) - 1));
      for (let k = 0; k < up; k++) win(mx0 + wide * (k + 1) / (up + 1), yb + B * 0.5);
    } else {
      /* Cartagena's wooden balcony as a box: a floor on brackets, posts and a top rail with the wall showing between.
         Its doors stand to either side of the house door below, so door, floor and opening never line up as a cross. */
      const inset = bal === 'long' ? B * 0.5 : wide * 0.2, bx0 = mx0 + inset, bx1 = mx1 - inset, out = 1.5 * B, t = B * 0.4;
      const wood = W.balcony || '#5b3a22', rail = W.rail || '#6b4a2a', nd = Math.max(2, Math.floor((bx1 - bx0) / (3 * B)));
      for (let k = 0; k < nd; k++) {
        const x = bx0 + (bx1 - bx0) * (k + 0.5) / nd;
        front(x - B * 0.75, yb + B * 0.5, x + B * 0.75, yb + B * 2.75, frameCol, 0.02);
        front(x - B * 0.5, yb + B * 0.5, x + B * 0.5, yb + B * 2.5, W.opening || '#3a2a1c', 0.04);
      }
      box(bx0, yb, mz1, bx1, yb + B * 0.5, mz1 + out, wood);
      const nb = bal === 'long' ? Math.max(2, Math.round((bx1 - bx0) / (4 * B)) + 1) : 2;
      for (let k = 0; k < nb; k++) { const x = bx0 + (bx1 - bx0 - t) * k / (nb - 1); box(x, yb - B, mz1, x + t, yb, mz1 + out * 0.6, wood); }
      const np = Math.max(2, Math.round((bx1 - bx0) / (2 * B)) + 1);
      for (let k = 0; k < np; k++) { const x = bx0 + (bx1 - bx0 - t) * k / (np - 1); box(x, yb + B * 0.5, mz1 + out - t, x + t, yb + B * 1.5, mz1 + out, rail); }
      box(bx0, yb + B * 1.5, mz1 + out - t, bx1, yb + B * 1.9, mz1 + out, rail);
      box(bx0, yb + B * 1.5, mz1, bx0 + t, yb + B * 1.9, mz1 + out, rail); box(bx1 - t, yb + B * 1.5, mz1, bx1, yb + B * 1.9, mz1 + out, rail);
    }
  }
  {                                                                 // the other three walls have windows too: the eye goes round a house (Daniel, 2026-12-16: "houses have bare backs"). None on a wall the wing stands against
    const deep = mz1 - mz0, O = W.opening || '#3a2a1c';
    const other = (face, a, y, k) => {
      const put = (a0, y0, a1, y1, col, out) => face === 'z0' ? box(a0, y0, mz0 - out, a1, y1, mz0, col) : face === 'x0' ? box(mx0 - out, y0, a0, mx0, y1, a1, col) : box(mx1, y0, a0, mx1 + out, y1, a1, col);
      put(a - B * 0.75, y - B * 0.25, a + B * 0.75, y + B * 1.75, frameCol, 0.02); put(a - B * 0.5, y, a + B * 0.5, y + B * 1.5, O, 0.04);
      if (lit && ((h >>> (5 + k)) & 1)) {                           // where someone is home, about half of these are lit
        if (face === 'z0') lamp(a - B * 0.5, y, mz0 - 0.05, a + B * 0.5, y + B * 1.5, mz0 - 0.04, h % 1000, false, face);
        else if (face === 'x0') lamp(mx0 - 0.05, y, a - B * 0.5, mx0 - 0.04, y + B * 1.5, a + B * 0.5, h % 1000, false, face);
        else lamp(mx1 + 0.04, y, a - B * 0.5, mx1 + 0.05, y + B * 1.5, a + B * 0.5, h % 1000, false, face);
      }
    };
    const rows = two ? [B * 1.5, yb + B * 0.5] : [B * 1.5]; let k = 0;
    if (wingAt !== 'z0') { const nb = Math.max(1, Math.min(3, Math.floor(wide / (3 * B)) - 1)); for (const y of rows) for (let i = 0; i < nb; i++) other('z0', mx0 + wide * (i + 1) / (nb + 1), y, k++); }
    const ns = deep >= 6 * B ? 2 : deep >= 2.5 * B ? 1 : 0;
    for (const face of ['x0', 'x1']) if (wingAt !== face) for (const y of rows) for (let i = 0; i < ns; i++) other(face, mz0 + deep * (i + 1) / (ns + 1), y, k++);
  }
  if (spec.chimney) { const x = mx0 + wide * 0.25, z = (mz0 + mz1) / 2; box(x, Hb, z, x + B, H + B * 1.5, z + B, W.chimney || '#8d7f6a'); }
}
function kitFor(id) {
  for (const k of ((VOX.kit || {}).houses) || []) if (k.prefix.some(pre => id.startsWith(pre))) return k;
  return {};
}
// a body with a stepped gable along its long side, the courses in two tones; gives back the height of the walls.
// A scorched house (1586) keeps its walls: its roof is charred and the upper courses have fallen in.
function roofed(x0, z0, x1, z1, H, roof, wallCol, jit, scorched, opt = {}) {
  const S = scorched ? ((VOX.kit || {}).scorched || {}) : null;
  const roofCol = S ? (S.roof || '#4a3328') : (VOX.roofs[roof] || VOX.roofs.tile);
  const steps = Math.max(1, Math.round(H * VOX.scale.roof_share / B)), Hb = snapB(H - steps * B);
  const alongX = opt.along == null ? (x1 - x0) >= (z1 - z0) : opt.along, o = roof === 'thatch' ? B * 0.6 : B * 0.4;
  if (opt.open) {                                                   // a shed: posts down both long sides, no walls
    const n = Math.max(2, Math.round((alongX ? x1 - x0 : z1 - z0)) + 1), t = B * 0.75;
    for (let k = 0; k < n; k++) for (const far of [0, 1]) {
      const a = (alongX ? x0 : z0) + ((alongX ? x1 - x0 : z1 - z0) - t) * k / (n - 1), b = far ? (alongX ? z1 : x1) - t : (alongX ? z0 : x0);
      if (alongX) box(a, 0, b, a + t, Hb, b + t, wallCol, jit); else box(b, 0, a, b + t, Hb, a + t, wallCol, jit);
    }
  } else box(x0, 0, z0, x1, Hb, z1, wallCol, jit);
  const f = opt.flush, ox0 = f === 'x0' ? 0 : o, ox1 = f === 'x1' ? 0 : o, oz0 = f === 'z0' ? 0 : o, oz1 = f === 'z1' ? 0 : o;
  const half = (alongX ? (z1 - z0) : (x1 - x0)) / 2 + o, cut = half / (steps + 0.6);
  const kept = S ? Math.max(1, Math.ceil(steps * (S.roof_left == null ? 0.5 : S.roof_left))) : steps;
  if (S) box(x0 + B, Hb, z0 + B, x1 - B, Hb + 0.02, z1 - B, S.inside || '#2a211c');          // the burnt-out inside, seen through the hole
  for (let i = 0; i < kept; i++) {
    const y0 = Hb + i * B, y1 = y0 + B, k = i * cut, tone = ((opt.tone || 0) + jit - (i % 2 ? 0.045 : 0) - i * 0.008) * (S ? (S.tone == null ? 0.35 : S.tone) : 1);   // a charred roof is so dark that the full shading (a shift of lightness, in linear light) took the darkest to flat black (studio QA of A3, 2026-12-17): it takes only a share
    if (alongX) box(x0 - ox0, y0, z0 - o + k, x1 + ox1, y1, z1 + o - k, roofCol, tone);
    else box(x0 - o + k, y0, z0 - oz0, x1 + o - k, y1, z1 + oz1, roofCol, tone);
  }
  return Hb;
}
function buildShip(p, H) {                                           // a ship placed on the map: her kind's model (boatModel, the same as one that sails), along her plot, the bow down-right as in the art
  const M = boatModel(p.sprite), alongX = p.w >= p.d, cx = p.c + p.w / 2, cz = p.r + p.d / 2, y = SHEET ? 0 : -B;   // on water a block below the street; on the contact sheet's board, which has no water, on the board (the small boats sank under it: studio QA, 2026-12-18)
  for (const b of M.boxes) {
    if (alongX) box(cx + b[0], y + b[1], cz + b[2], cx + b[3], y + b[4], cz + b[5], b[6], b[7]);
    else box(cx - b[5], y + b[1], cz + b[0], cx - b[2], y + b[4], cz + b[3], b[6], b[7]);
  }
}
function ceibaBed(p) {                                            // the plaza's ceiba stands in a round bed of packed earth, edged with a low stone kerb (Daniel, 2026-12-23: "make a dirt circle around ceiba, ie make plaza look better"); built before the tree so it stays still when the crown sways
  const cx = p.c + p.w, cz = p.r + p.d, g = p.scale ? p.scale / 1.5 : 1, sw = (p.stretch || [1])[0], R = Math.min(Math.min(p.w, p.d) - 0.1, 0.75 * g * sw + 0.5), s = B / 2;   // half a tile beyond the crown, inside its ground
  const earth = (VOX.ground['1'] || ['#c2a074'])[0];               // the streets' packed earth
  const half = (rad, z) => { const m = Math.abs(z + s / 2); return m >= rad ? 0 : Math.round(Math.sqrt(rad * rad - m * m) / s) * s; };   // a row's half width on a circle, in half blocks
  for (let z = -R - s; z < R + s - 1e-6; z += s) {                // row by row: the earth, and the kerb a half block wider round it, standing a little above
    const k = half(R + s, z), e = half(R, z);
    if (e > 0) { box(cx - e, 0, cz + z, cx + e, 0.06, cz + z + s, earth, -0.03); box(cx - k, 0, cz + z, cx - e, 0.08, cz + z + s, '#a3957a', 0.02); box(cx + e, 0, cz + z, cx + k, 0.08, cz + z + s, '#a3957a', 0.02); }
    else if (k > 0) box(cx - k, 0, cz + z, cx + k, 0.08, cz + z + s, '#a3957a', 0.02);
  }
}
function buildProp(p, sp, H) {
  const k = p.centre ? 1 : 0.5, cx = p.c + p.w * k, cz = p.r + p.d * k, id = p.sprite, Tr = VOX.trees;   // a centred item ('centre': the plaza set's ceiba) stands on the middle of its ground, which runs to (c + 2w, r + 2d)
  if (id === 'ceiba') {                                             // a great tree: a thick trunk, the crown in three tiers, kept inside its own plot
    const g = p.scale ? p.scale / 1.5 : 1;                         // with a scale, all of it grows: 1.5 is the size the Plaza Mayor's was drawn at (Daniel, 2026-12-23: "x2 in size all around")
    const [sw, sh] = p.stretch || [1, 1], gw = g * sw, gh = g * sh;   // stretch [wide, tall] (Daniel, 2026-12-23: "1.5x wider and .25x shorter")
    const r = Math.min(0.75 * gw, Math.min(p.w, p.d) * k - 0.05), y = Math.max(snapB(5 * B * sh), snapB(H * 0.5 * sh)), t = 0.11 * gw, f = 0.17 * gw;
    box(cx - t, 0, cz - t, cx + t, y + B * gh, cz + t, Tr.trunk); box(cx - f, 0, cz - f, cx + f, B * gh, cz + f, Tr.trunk, -0.04);
    box(cx - r * 0.8, y, cz - r * 0.8, cx + r * 0.8, y + B * gh, cz + r * 0.8, Tr.leaves, -0.05); box(cx - r, y + B * gh, cz - r, cx + r, y + 3 * B * gh, cz + r, Tr.leaves, 0.02);
    box(cx - r * 0.7, y + 3 * B * gh, cz - r * 0.7, cx + r * 0.7, y + 4 * B * gh, cz + r * 0.7, Tr.leaves, 0.06); box(cx - r * 0.35, y + 4 * B * gh, cz - r * 0.35, cx + r * 0.35, y + 4.75 * B * gh, cz + r * 0.35, Tr.leaves, 0.09);
    return;
  }
  if (id === 'palma') {                                             // a palm: a thin leaning trunk, fronds in a cross that droop at their ends
    const y = snapB(H * 0.8), t = 0.06;
    for (let i = 0; i < 4; i++) box(cx - t + i * 0.03, y * i / 4, cz - t, cx + t + i * 0.03, y * (i + 1) / 4 + 0.01, cz + t, Tr.trunk, (i % 2) * 0.04);
    const px = cx + 0.09;
    box(px - 0.45, y, cz - 0.09, px + 0.45, y + B * 0.5, cz + 0.09, Tr.leaves, 0.03); box(px - 0.09, y, cz - 0.45, px + 0.09, y + B * 0.5, cz + 0.45, Tr.leaves, 0.03);
    for (const [dx, dz] of [[1, 0], [-1, 0], [0, 1], [0, -1]]) box(px + dx * 0.45 - (dx ? 0.1 : 0.09), y - B * 0.6, cz + dz * 0.45 - (dz ? 0.1 : 0.09), px + dx * 0.45 + (dx ? 0.1 : 0.09), y + B * 0.1, cz + dz * 0.45 + (dz ? 0.1 : 0.09), Tr.leaves, -0.04);
    box(px - 0.14, y + B * 0.5, cz - 0.14, px + 0.14, y + B, cz + 0.14, Tr.leaves, 0.07);
    return;
  }
  if (id === 'arbusto') { box(cx - 0.3, 0, cz - 0.3, cx + 0.3, 0.5, cz + 0.3, Tr.leaves); return; }
  const w = Math.min(0.35, p.w / 2 - 0.1), d = Math.min(0.35, p.d / 2 - 0.1);
  box(cx - w, 0, cz - d, cx + w, Math.min(H, 0.6), cz + d, '#8a6a44', ((hash(id) % 5) - 2) * 0.03);
}
function buildStall(p, H, rule) {                                   // a market stall: an awning of cloth on four posts, open all round, a counter with its wares on the sides the eye sees
  const P = VOX.props.stall, e = 0.12, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, t = B * 0.3, big = p.w >= 2 && p.d >= 2;
  const key = p.sprite + ':' + p.c + ',' + p.r, h = hash(key), Hp = big ? 5 * B : 4 * B, thatch = (h >>> 5) % 100 < (P.thatch_share == null ? 0.35 : P.thatch_share) * 100;   // thatch or cloth: both (Daniel, 2026-12-21, B3)
  const cloth = thatch ? VOX.roofs.thatch : (VOX.kit.cloth || [P.cloth])[h % (VOX.kit.cloth || [P.cloth]).length], th = thatch ? B * 0.25 : 0;
  const kind = (/puesto_([a-z]+)/.exec(p.sprite) || [])[1], goods = P.goods[kind] || P.goods.other;
  for (const [x, z, up] of [[x0, z0, B], [x1 - t, z0, B], [x0, z1 - t, 0], [x1 - t, z1 - t, 0]]) box(x, 0, z, x + t, Hp + up, z + t, P.post);
  const mz = (z0 + z1) / 2;                                         // the awning falls toward the street in two strips; a valance hangs from its edge
  box(x0 - B * 0.3, Hp + B, z0 - B * 0.3, x1 + B * 0.3, Hp + B * 1.3 + th, mz, cloth, 0.03); box(x0 - B * 0.3, Hp + B * 0.4, mz, x1 + B * 0.3, Hp + B * 0.7 + th, z1 + B * 0.5, cloth, -0.03);   // thatch lies thicker
  if (thatch) for (let x = x0 - B * 0.3, i = 0; x < x1 + B * 0.3 - 1e-6; x += B * 0.5, i++) box(x, Hp - B * (0.1 + 0.15 * (hash(key + 'f' + i) % 3)), z1 + B * 0.35, Math.min(x + B * 0.5, x1 + B * 0.3), Hp + B * 0.4, z1 + B * 0.55, cloth, -0.1 - 0.03 * (i % 2));   // a ragged fringe of straw
  else box(x0 - B * 0.3, Hp, z1 + B * 0.4, x1 + B * 0.3, Hp + B * 0.4, z1 + B * 0.5, cloth, -0.08);
  const ch = B * 1.4, put = (ax0, az0, ax1, az1) => {                // a counter, and wares on it by the hash of the place
    box(ax0, 0, az0, ax1, ch, az1, P.counter); box(ax0 - 0.02, ch, az0 - 0.02, ax1 + 0.02, ch + B * 0.15, az1 + 0.02, P.counter, 0.06);
    const alongX = ax1 - ax0 >= az1 - az0, n = Math.max(2, Math.round((alongX ? ax1 - ax0 : az1 - az0) / (B * 0.9)));
    for (let k = 0; k < n; k++) {
      const g = goods[(h + k * 7) % goods.length], f0 = (k + 0.12) / n, f1 = (k + 0.88) / n, gh = B * (0.35 + ((h >>> k) % 3) * 0.15);
      if (alongX) box(ax0 + (ax1 - ax0) * f0, ch + B * 0.15, az0 + 0.03, ax0 + (ax1 - ax0) * f1, ch + B * 0.15 + gh, az1 - 0.03, g, (k % 2) * 0.04);
      else box(ax0 + 0.03, ch + B * 0.15, az0 + (az1 - az0) * f0, ax1 - 0.03, ch + B * 0.15 + gh, az0 + (az1 - az0) * f1, g, (k % 2) * 0.04);
    }
  };
  put(x0 + t, z1 - t - B * 1.1, x1 - t, z1 - t);
  if (big) { put(x1 - t - B * 1.1, z0 + t, x1 - t, z1 - t - B * 1.3); box(x0 + B, 0, z0 + B, x0 + 2.2 * B, B, z0 + 2.2 * B, P.basket); box(x0 + B * 1.1, B, z0 + B * 1.1, x0 + 2.1 * B, B * 1.3, z0 + 2.1 * B, goods[h % goods.length]); }
}
function buildSacks(p, H, rule) {                                   // sacks in a heap; with 'bales', bales of cloth bound with cord; with 'hay', a rick on its pole
  const P = VOX.props.sacks, cx = p.c + p.w / 2, cz = p.r + p.d / 2, s = B;
  if (rule.hay) {
    box(cx - 0.04, 0, cz - 0.04, cx + 0.04, Math.max(5 * B, H), cz + 0.04, P.wood);
    for (let i = 0; i < 4; i++) { const r = B * (1.6 - i * 0.35); box(cx - r, i * B, cz - r, cx + r, (i + 1) * B, cz + r, P.hay, (i % 2) * 0.05); }
    return;
  }
  if (rule.bales) {
    for (const [dx, dz, y] of [[-1.05, -0.5, 0], [0.05, -0.5, 0], [-0.5, -0.4, 1]]) {
      const x = cx + dx * s, z = cz + dz * s, y0 = y * s * 0.9;
      box(x, y0, z, x + s, y0 + s * 0.9, z + s * 1.3, P.bale, y * 0.05 + dx * 0.02); box(x - 0.01, y0 + s * 0.4, z - 0.01, x + s + 0.01, y0 + s * 0.5, z + s * 1.3 + 0.01, P.cord); box(x + s * 0.45, y0 - 0.0, z - 0.01, x + s * 0.55, y0 + s * 0.9 + 0.01, z + s * 1.3 + 0.01, P.cord);
    }
    return;
  }
  for (const [dx, dz, y, r] of [[-1.1, -0.6, 0, 0], [0, -0.7, 0, 1], [-0.6, 0.35, 0, 1], [-0.55, -0.35, 1, 0]]) {   // sacks: plump, lying this way and that, one on top, each tied at the neck
    const x = cx + dx * s, z = cz + dz * s, y0 = y * s * 0.6, w = r ? s * 0.8 : s * 1.2, d = r ? s * 1.2 : s * 0.8;
    box(x + 0.02, y0, z, x + w - 0.02, y0 + s * 0.6, z + d, P.sack, y * 0.06 - dx * 0.02); box(x, y0 + s * 0.08, z + 0.02, x + w, y0 + s * 0.52, z + d - 0.02, P.sack, y * 0.06 - dx * 0.02);
    if (r) box(x + w * 0.35, y0 + s * 0.2, z + d, x + w * 0.65, y0 + s * 0.45, z + d + 0.04, P.cord); else box(x + w, y0 + s * 0.2, z + d * 0.35, x + w + 0.04, y0 + s * 0.45, z + d * 0.65, P.cord);
  }
}
function buildFountain(p, H) {                                      // a stone basin of water, a pillar, an upper bowl
  const F = VOX.props.fountain, e = F.inset * B;
  const x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  const rim = F.rim_blocks * B, t = B;
  box(x0 - B * 0.5, 0, z0 - B * 0.5, x1 + B * 0.5, B * 0.5, z1 + B * 0.5, F.step);          // the step round it
  box(x0, 0, z0, x1, rim, z0 + t, F.stone); box(x0, 0, z1 - t, x1, rim, z1, F.stone);        // the basin's four walls
  box(x0, 0, z0 + t, x0 + t, rim, z1 - t, F.stone, -0.02); box(x1 - t, 0, z0 + t, x1, rim, z1 - t, F.stone, -0.02);
  box(x0 + t, 0, z0 + t, x1 - t, rim - B * 0.5, z1 - t, F.water);                             // the water, below the rim
  const top = snapB(Math.min(Math.max(H, F.min_blocks * B), F.max_blocks * B));
  box(cx - B, 0, cz - B, cx + B, top - B, cz + B, F.stone, 0.02);                             // the pillar
  box(cx - 2 * B, top - B, cz - 2 * B, cx + 2 * B, top, cz + 2 * B, F.stone, -0.03);          // the upper bowl
  box(cx - 1.5 * B, top, cz - 1.5 * B, cx + 1.5 * B, top + B * 0.25, cz + 1.5 * B, F.water);
  box(cx - B * 0.5, top, cz - B * 0.5, cx + B * 0.5, top + B, cz + B * 0.5, F.stone, 0.04);   // the finial
}
function buildLantern(p, H) {                                       // a post, a lamp, a cap
  const L = VOX.props.lantern, cx = p.c + p.w / 2, cz = p.r + p.d / 2, hw = L.post_width * B / 2;
  const top = snapB(Math.min(Math.max(H, L.min_blocks * B), L.max_blocks * B));
  box(cx - hw * 2, 0, cz - hw * 2, cx + hw * 2, B * 0.5, cz + hw * 2, L.post);                // the foot
  box(cx - hw, 0, cz - hw, cx + hw, top - B, cz + hw, L.post);
  box(cx - B * 0.5, top - B, cz - B * 0.5, cx + B * 0.5, top, cz + B * 0.5, L.lamp);
  lamp(cx - B * 0.52, top - B, cz - B * 0.52, cx + B * 0.52, top, cz + B * 0.52, hash(p.c + ':' + p.r) % 1000, true);
  box(cx - B * 0.7, top, cz - B * 0.7, cx + B * 0.7, top + B * 0.3, cz + B * 0.7, L.post);
}
/* Things that are not houses (studio QA, 2026-12-15: the pillory, the wells, the palisade, the vats, the sheds and the
   market stood as little houses). Sizes and colours under props in studio/voxels.json. */
const clampH = (H, P) => snapB(Math.min(Math.max(H, (P.min_blocks || 2) * B), (P.max_blocks || 12) * B));
function buildColumn(p, H) {                                        // the rollo: a stone column on two steps, a cap
  const P = VOX.props.column, cx = p.c + p.w / 2, cz = p.r + p.d / 2, top = clampH(H, P);
  box(cx - 2 * B, 0, cz - 2 * B, cx + 2 * B, B * 0.5, cz + 2 * B, P.step); box(cx - 1.5 * B, B * 0.5, cz - 1.5 * B, cx + 1.5 * B, B, cz + 1.5 * B, P.step, 0.03);
  box(cx - B * 0.5, B, cz - B * 0.5, cx + B * 0.5, top - B * 0.5, cz + B * 0.5, P.stone);
  box(cx - B, top - B * 0.5, cz - B, cx + B, top, cz + B, P.stone, -0.03);
}
function buildWell(p, H) {                                          // after their pictures (studio QA, 2026-12-18: a trough under a frame of two posts and a beam read as gallows): a round stone curb with water in it, and over it
  // pozo: two short posts under a little tiled roof, the windlass and its bucket; pozo_grande: a round stone base, two stone pillars under a wooden beam, the pulley, the bucket on the rim, the trough beside
  const P = VOX.props.well, cx = p.c + p.w / 2, cz = p.r + p.d / 2, big = Math.min(p.w, p.d) >= 3 || /grande/.test(p.sprite), t = B * 0.5;
  const round = (r, y0, y1, col, jit) => { box(cx - r, y0, cz - r * 0.42, cx + r, y1, cz + r * 0.42, col, jit); box(cx - r * 0.42, y0, cz - r, cx + r * 0.42, y1, cz + r, col, jit); box(cx - r * 0.72, y0, cz - r * 0.72, cx + r * 0.72, y1, cz + r * 0.72, col, jit); };   // a ring of boxes that reads round
  const r = big ? Math.max(3 * B, Math.min(p.w, p.d) * 0.3) : Math.max(1.5 * B, Math.min(p.w, p.d) / 2 - B), rim = (P.rim_blocks || 2) * B * (big ? 1.5 : 1.25), base = big ? B * 0.5 : 0;
  if (big) { round(r * 1.75, 0, B * 0.25, P.stone, -0.04); round(r * 1.45, B * 0.25, base, P.stone, 0.02); }
  round(r, base, base + rim, P.stone);
  round(r - t, base + rim, base + rim + 0.02, P.water);
  const bucket = (x, y, z) => { box(x - B * 0.35, y, z - B * 0.35, x + B * 0.35, y + B * 0.6, z + B * 0.35, P.wood, 0.05); box(x - B * 0.4, y + B * 0.5, z - B * 0.4, x + B * 0.4, y + B * 0.6, z + B * 0.4, P.wood, -0.06); };
  if (big) {
    const top = Math.max(base + rim + 5 * B, Math.min(clampH(H, P), base + rim + 7 * B)), w = B * 1.1;
    for (const d of [-1, 1]) box(cx + d * (r + w * 0.2) - w / 2, base, cz - w / 2, cx + d * (r + w * 0.2) + w / 2, top, cz + w / 2, P.stone, d * 0.02);
    box(cx - r - w, top, cz - B * 0.45, cx + r + w, top + B * 0.8, cz + B * 0.45, P.wood, -0.03);
    box(cx - B * 0.3, top - B * 0.9, cz - B * 0.25, cx + B * 0.3, top, cz + B * 0.25, P.pulley || '#4a4540');
    box(cx - 0.02, base + rim + B, cz - 0.02, cx + 0.02, top - B * 0.9, cz + 0.02, P.rope || '#a8875a');
    bucket(cx + r * 0.55, base + rim, cz + r * 0.35);
    const tx0 = cx + r * 0.6, tz0 = cz + r + B * 0.5;                // the trough, before the curb
    box(tx0, base, tz0, tx0 + 4 * B, base + B * 1.2, tz0 + 1.5 * B, P.stone, 0.03); box(tx0 + B * 0.3, base + B * 1.2, tz0 + B * 0.3, tx0 + 4 * B - B * 0.3, base + B * 1.22, tz0 + 1.2 * B, P.water);
  } else {
    const top = base + rim + 3 * B;
    for (const d of [-1, 1]) box(cx + d * r - t / 2, base + rim * 0.5, cz - t / 2, cx + d * r + t / 2, top, cz + t / 2, P.wood);
    box(cx - r, top - B * 1.4, cz - B * 0.15, cx + r, top - B * 1.1, cz + B * 0.15, P.wood, -0.05);   // the windlass
    const roof = VOX.roofs.tile, o = B * 0.5;
    box(cx - r - o, top, cz - r * 0.7 - o, cx + r + o, top + B * 0.5, cz + r * 0.7 + o, roof, -0.02); box(cx - r - o, top + B * 0.5, cz - r * 0.35, cx + r + o, top + B, cz + r * 0.35, roof, -0.06);
    bucket(cx + r * 0.3, top - B * 2.6, cz);
  }
}
function buildCross(p, H) {                                         // a wayside cross on a stone step
  const P = VOX.props.cross, cx = p.c + p.w / 2, cz = p.r + p.d / 2, top = clampH(H, P), t = B * 0.5;
  box(cx - B, 0, cz - B, cx + B, B * 0.5, cz + B, P.step);
  box(cx - t / 2, B * 0.5, cz - t / 2, cx + t / 2, top, cz + t / 2, P.wood);
  box(cx - B, top - 1.5 * B, cz - t / 2, cx + B, top - B, cz + t / 2, P.wood, -0.02);
}
function buildFence(p, H) {                                         // a palisade: stakes of uneven height down the long side
  const P = VOX.props.fence, alongX = p.w >= p.d, len = alongX ? p.w : p.d, top = clampH(H, P), n = Math.max(2, Math.round(len / (B * 1.25)));
  for (let k = 0; k < n; k++) {
    const a = (alongX ? p.c : p.r) + len * k / n, h = top - ((hash(p.sprite + k) % 3) * B * 0.5), m = (alongX ? p.r + p.d / 2 : p.c + p.w / 2) - B * 0.5;
    if (alongX) box(a, 0, m, a + B, h, m + B, P.wood, ((k % 3) - 1) * 0.03); else box(m, 0, a, m + B, h, a + B, P.wood, ((k % 3) - 1) * 0.03);
  }
}
function buildVats(p) {                                             // open tubs of dye or brine, in rows
  const P = VOX.props.vats, s = (P.size_blocks || 3) * B, h = (P.height_blocks || 2) * B;
  for (let x = p.c + B; x + s <= p.c + p.w - B + 1e-6; x += s + B) for (let z = p.r + B; z + s <= p.r + p.d - B + 1e-6; z += s + B) {
    box(x, 0, z, x + s, h, z + s, P.wood, ((hash(x + ':' + z) % 3) - 1) * 0.03);
    box(x + B * 0.5, h, z + B * 0.5, x + s - B * 0.5, h + 0.02, z + s - B * 0.5, P.liquid[hash(z + ':' + x) % P.liquid.length]);
  }
}
/* The poor quarter's bohío (plan B2, the poor housing concept, approved 2026-12-21): a one-room hut of daub or of upright
   cane under a steep palm thatch, a low door and a shuttered window on the faces the camera sees, its yard on the plot in
   front and to the side behind a fence of stakes a block wide (the concept's finer pickets are left out: the triangle
   budget), and in the yard, by the house's own hash, pots, a hearth under a lean-to, hens, and behind the house a papaya
   or a plantain, or else the concept's well under its plank roof or a hammock slung between two posts (2026-12-23). */
function buildHut(p, H, rule) {
  const P = VOX.props.hut, R = VOX.roofs, h = hash(p.sprite + ':' + p.c + ',' + p.r), L = lay(p, 0.05), jit = ((h % 5) - 2) * 0.015;
  const yard = L.W >= 1.5, side = yard && L.L >= 1.5, cane = (h >>> 3) % 100 < (P.cane_share || 0) * 100;
  const wallCol = cane ? P.cane[(h >>> 5) % P.cane.length] : P.daub[(h >>> 5) % P.daub.length];
  const tones = (VOX.kit || {}).roof_tones || [0], tone = tones[(h >>> 19) % tones.length], walls = P.wall_blocks || [3];   // each roof a shade and each hut a height of its own
  const u0 = B * 0.25, v0 = B * 0.25, u1 = side ? snapB(L.L - (P.side_yard || 3) * B) - B * 0.25 : L.L - B * 0.25, v1 = yard ? snapB(L.W - (P.front_yard || 3) * B) - B * 0.25 : L.W - B * 0.25;
  const hw = walls[(h >>> 21) % walls.length] * B, ud = u0 + B, vc = (v0 + v1) / 2;
  L.put(u0, v0, u1, v1, 0, hw, wallCol, jit);
  if (cane) {                                                       // upright cane on the seen faces, light and dark by turns
    for (let u = u0, k = 0; u < u1 - 1e-6; u += B / 2, k++) L.put(u, v1, Math.min(u1, u + B / 2), v1 + 0.03, 0, hw, wallCol, jit + (k % 2 ? -0.07 : 0.02));
    for (let v = v0, k = 0; v < v1 - 1e-6; v += B / 2, k++) L.put(u1, v, u1 + 0.03, Math.min(v1, v + B / 2), 0, hw, wallCol, jit + (k % 2 ? -0.07 : 0.02));
  }
  L.put(ud, v1, ud + B, v1 + 0.05, 0, 2 * B, P.dark); L.put(ud - B * 0.15, v1, ud + B * 1.15, v1 + 0.07, 2 * B, 2.25 * B, P.wood);   // the low door and its lintel
  L.put(u1, vc - B * 0.5, u1 + 0.05, vc + B * 0.5, 1.25 * B, 2.25 * B, P.dark); L.put(u1, vc + B * 0.5, u1 + 0.08, vc + B, 1.25 * B, 2.25 * B, P.wood);   // a window, its shutter open
  if (u1 - u0 >= 5 * B) { const uw = u1 - 2 * B; L.put(uw, v1, uw + B, v1 + 0.05, 1.25 * B, 2.25 * B, P.dark); L.put(uw + B, v1, uw + 1.5 * B, v1 + 0.08, 1.25 * B, 2.25 * B, P.wood); }
  const hip = (h >>> 23) % 100 < (P.hip_share || 0) * 100;          // thatch hipped at its ends, or a gable filled with the wall's daub
  roofOn(L, u0, v0, u1, v1, hw, { col: R.thatch, pitch: P.roof_pitch || 1.3, wall: hip ? null : wallCol, hip, jit: jit + tone });
  if (!yard) return;
  // the yard: in front, and to the side where the plot allows, swept to bare earth and fenced all round with pickets half a block thick on a rail
  L.put(0, v1, L.L, L.W, 0, 0.015, P.yard, jit); if (side) L.put(u1, 0, L.L, v1, 0, 0.015, P.yard, jit);
  const e = B * 0.4, ps = B * 0.25, gate = [ud - B * 0.1, ud + B * 1.1];
  const runs = side ? [[e, v1, e, L.W - e], [e, L.W - e, L.L - e, L.W - e], [L.L - e, L.W - e, L.L - e, e], [L.L - e, e, u1, e]] : [[e, v1, e, L.W - e], [e, L.W - e, L.L - e, L.W - e], [L.L - e, L.W - e, L.L - e, v1]];
  runs.forEach(([a0, b0, a1, b1], ri) => {
    const len = Math.hypot(a1 - a0, b1 - b0), n = Math.max(1, Math.ceil(len / B)), at = [];
    for (let k = (ri ? 1 : 0); k <= n; k++) {                       // each corner post once: a run starts where the last ended
      const u = a0 + (a1 - a0) * k / n, v = b0 + (b1 - b0) * k / n, inGate = ri === 1 && u > gate[0] && u < gate[1];
      at.push(inGate ? null : [u, v]);
      if (!inGate) L.put(u - ps, v - ps, u + ps, v + ps, 0, 1.75 * B + ((hash(p.c + ':' + p.r + ':' + ri + ':' + k) % 3) - 1) * B * 0.2, P.stake, k % 2 ? -0.06 : 0.02);
    }
    const first = ri ? [a0, b0] : at[0];                            // the rail, post to post, broken at the gate
    for (let k = 0; k < at.length; k++) {
      const A = k ? at[k - 1] : first, Bq = at[k]; if (!A || !Bq || (k === 0 && !ri)) continue;
      L.put(Math.min(A[0], Bq[0]) - B * 0.1, Math.min(A[1], Bq[1]) - B * 0.1, Math.max(A[0], Bq[0]) + B * 0.1, Math.max(A[1], Bq[1]) + B * 0.1, 1.1 * B, 1.3 * B, P.stake, -0.1);
    }
  });
  const pot = (u, v, s = 0.75) => { L.put(u, v, u + s * B, v + s * B, 0, s * B, P.pot, -0.02); L.put(u + s * B * 0.2, v + s * B * 0.2, u + s * B * 0.8, v + s * B * 0.8, s * B, s * B * 1.35, P.pot, 0.03); };
  pot(ud + 1.4 * B, v1 + 0.3 * B); if ((h >>> 9) & 1) pot(ud + 2.3 * B, v1 + 0.35 * B, 0.55);
  const fire = side && (h >>> 11) % 100 < (P.fire_share || 0) * 100;
  if (fire) {                                                       // the hearth in the yard's far corner: a raised clay stove under a lean-to, its fire above the fence
    const fu = u1 + B * 0.6, fv = v1 + B * 0.4, fw = Math.min(2 * B, L.L - e - ps - fu - B * 0.1), fd = Math.min(2 * B, L.W - e - ps - fv - B * 0.1), fy = 2.75 * B;
    for (const [a, b] of [[fu, fv + fd - B * 0.3], [fu + fw - B * 0.3, fv + fd - B * 0.3], [fu, fv], [fu + fw - B * 0.3, fv]]) L.put(a, b, a + B * 0.3, b + B * 0.3, 0, fy, P.wood);
    L.put(fu - B * 0.15, fv - B * 0.15, fu + fw + B * 0.15, fv + fd + B * 0.15, fy, fy + B * 0.3, R.thatch, -0.03 + tone);
    const cu = fu + fw / 2, cv = fv + fd / 2, sy = 1.25 * B;
    L.put(cu - 0.45 * B, cv - 0.4 * B, cu + 0.45 * B, cv + 0.4 * B, 0, sy, P.stove); L.put(cu - 0.3 * B, cv - 0.3 * B, cu + 0.3 * B, cv + 0.3 * B, sy, sy + 0.2 * B, P.ember);
    L.put(cu - 0.3 * B, cv - 0.25 * B, cu + 0.3 * B, cv + 0.25 * B, sy + 0.2 * B, sy + 0.65 * B, P.dark);   // the cooking pot on the fire
    const q = L.w(cu - 0.35 * B, cv - 0.35 * B, cu + 0.35 * B, cv + 0.35 * B); lamp(q[0], sy, q[1], q[2], sy + 0.22 * B, q[3], h % 1000, true);   // its glow at night
  }
  const back = (h >>> 13) % 100 < (P.plant_share || 0) * 100 ? 'plant' : (h >>> 25) % 100 < (P.well_share || 0) * 100 ? 'well' : 'hammock';   // the side yard behind the house holds one thing
  if (side && back !== 'plant') {
    const pu = (u1 + L.L - e - ps) / 2;
    if (back === 'well') hutWell(L, pu, v0 + 1.75 * B, P, jit);
    else if (v1 - v0 >= 3.5 * B) hammockAt(L, pu, v0 + 0.5 * B, v1 - 0.3 * B, P, h);   // the back post clear of the back fence's pickets (studio QA 2026-12-23)
  }
  if (side && back === 'plant') {                                    // in the side yard, behind: a papaya, or a plantain, its leaves clear of the wall and the fence
    const pu = (u1 + L.L - e - ps) / 2, pv = v0 + 2 * B, r = Math.max(B * 0.5, Math.min(pu - u1 - B * 0.6, L.L - e - ps - pu - B * 0.1, 1.2 * B));
    if ((h >>> 15) & 1) {
      L.put(pu - B * 0.15, pv - B * 0.15, pu + B * 0.15, pv + B * 0.15, 0, 4 * B, P.trunk);
      for (const [a, b, c, d] of [[-r, -0.2 * B, 0, 0.2 * B], [0, -0.2 * B, r, 0.2 * B], [-0.2 * B, -1.1 * B, 0.2 * B, 0], [-0.2 * B, 0, 0.2 * B, 1.1 * B]]) L.put(pu + a, pv + b, pu + c, pv + d, 4 * B, 4.3 * B, P.leaf, a + b < 0 ? -0.05 : 0.02);
      for (const [a, b] of [[0.15, -0.3], [-0.45, 0.15]]) L.put(pu + a * B, pv + b * B, pu + (a + 0.3) * B, pv + (b + 0.3) * B, 3.35 * B, 3.8 * B, P.fruit);
    } else {
      L.put(pu - B * 0.25, pv - B * 0.25, pu + B * 0.25, pv + B * 0.25, 0, 2.5 * B, P.stalk);
      L.put(pu - r, pv - B * 0.25, pu + r, pv + B * 0.25, 2.5 * B, 2.75 * B, P.leaf, -0.03); L.put(pu - B * 0.25, pv - 1.2 * B, pu + B * 0.25, pv + 1.2 * B, 2.2 * B, 2.45 * B, P.leaf, 0.04);
      L.put(pu - r * 0.7, pv - B * 0.2, pu - r * 0.7 + B * 0.4, pv + B * 0.2, 2.75 * B, 3.4 * B, P.leaf, 0.06);   // a leaf still furled, upright
    }
  }
  if ((h >>> 17) % 100 < (P.hen_share || 0) * 100) {                // a hen in the front yard, between the pots and the fence, clear of the hearth
    const hu = ud + 2.2 * B, hv = L.W - e - ps - 0.75 * B;
    L.put(hu, hv, hu + 0.6 * B, hv + 0.4 * B, 0.1 * B, 0.5 * B, P.hen); L.put(hu + 0.5 * B, hv + 0.1 * B, hu + 0.75 * B, hv + 0.3 * B, 0.45 * B, 0.75 * B, P.hen); L.put(hu + 0.55 * B, hv + 0.15 * B, hu + 0.7 * B, hv + 0.25 * B, 0.75 * B, 0.85 * B, P.comb);
  }
}
function hutWell(L, u, v, P, jit) {                                 // the concept's yard well: a square curb of grey stones, water, two posts under a little gabled roof of planks, the windlass
  const W = P.well || {}, s = (W.curb || 1.5) * B / 2, t = B * 0.3, top = (W.posts || 2.75) * B, k = [-0.05, 0.03, -0.02, 0.05];
  [[u - s, v - s, u + s, v - s + t], [u - s, v + s - t, u + s, v + s], [u - s, v - s + t, u - s + t, v + s - t], [u + s - t, v - s + t, u + s, v + s - t]].forEach(([a, b, c, d], i) => L.put(a, b, c, d, 0, B, P.stone, jit + k[i]));   // the curb, a stone each side a shade apart
  L.put(u - s + t, v - s + t, u + s - t, v + s - t, 0, B * 0.55, W.water || '#26343a');                     // the well's mouth, dark and low in the curb (studio QA 2026-12-23: bright and full it read as a basin)
  for (const d of [-1, 1]) L.put(u - B * 0.12, v + d * s - (d > 0 ? B * 0.24 : 0), u + B * 0.12, v + d * s + (d < 0 ? B * 0.24 : 0), B, top, P.wood);
  L.put(u - B * 0.08, v - s, u + B * 0.08, v + s, top - B * 1.1, top - B * 0.95, P.wood, -0.05);                // the windlass, post to post
  const o = B * 0.35;
  L.put(u - s * 0.6 - o * 0.5, v - s - o, u + s * 0.6 + o * 0.5, v + s + o, top, top + B * 0.2, W.roof || P.stake, -0.02); // the roof's two slopes, stepped
  L.put(u - s * 0.25, v - s - o, u + s * 0.25, v + s + o, top + B * 0.2, top + B * 0.45, W.roof || P.stake, 0.03);
}
function hammockAt(L, u, va, vb, P, h) {                             // a hammock of cotton slung high between two posts as thick as the pickets and taller, sagging a block, its ends drawn in to the cords (studio QA 2026-12-23: low and thin it hid behind the fence)
  const M = P.hammock || {}, w = B * 0.4, n = 8, y0 = (M.ends || 2.4) * B, sag = (M.sag || 1) * B, top = (M.posts || 2.9) * B, p = B * 0.5, c0 = va + p + B * 0.2, c1 = vb - p - B * 0.2;
  for (const v of [va, vb - p]) L.put(u - p / 2, v, u + p / 2, v + p, 0, top, P.wood);
  const bands = M.bands || ['#b0523c'], band = bands[(h >>> 27) % bands.length];
  const yAt = k => y0 - sag * Math.sin(Math.PI * (k + 0.5) / n);    // the top of segment k
  for (let k = 0; k < n; k++) {                                     // each segment hangs down to meet the next toward the middle, so the cloth runs unbroken (studio QA re-check 2026-12-23: thin slabs floated apart)
    const t0 = k / n, t1 = (k + 1) / n, y = yAt(k), inner = k < n / 2 ? Math.min(y, yAt(k + 1)) : Math.min(y, yAt(k - 1)), end = k === 0 || k === n - 1, ww = end ? w * 0.55 : w;
    L.put(u - ww, c0 + (c1 - c0) * t0, u + ww, c0 + (c1 - c0) * t1, inner - B * 0.1, y, end ? band : M.cloth || '#e9e1cf', k % 2 ? -0.03 : 0.02);
  }
  const ye = yAt(0);
  for (const [a, b] of [[va + p, c0], [c1, vb - p]]) L.put(u - B * 0.05, a, u + B * 0.05, b, ye - B * 0.06, y0, M.rope || '#a8875a');   // the cords to the posts
}
function buildShed(p, H, rule) {                                    // a roof on posts: the drying shed; the market hall on white pillars; with 'hip', a shed under four slopes of tile; with 'gable', two (the quay's warehouses, as the harbour concept's). 'goods' sets wares under it
  const P = VOX.props.shed, e = 0.1, post = rule.post || P.post;
  if (rule.hip || rule.gable) {
    const L = lay(p, e), Hp = Math.max(3 * B, snapB(H * 0.45)), n = Math.max(2, Math.round(L.L / (4 * B))), t = B * 0.6;
    for (let k = 0; k <= n; k++) for (const v of [0, L.W - t]) { const u = (L.L - t) * k / n; L.put(u, v, u + t, v + t, 0, Hp, post); }
    roofOn(L, 0, 0, L.L, L.W, Hp, { hip: !rule.gable });
  } else roofed(p.c + e, p.r + e, p.c + p.w - e, p.r + p.d - e, H, rule.roof || 'tile', post, 0, false, { open: true });
  if (rule.goods) {                                                 // along the two sides that are seen, where the roof does not hide them
    const C = VOX.props.crates, K = VOX.props.barrels, x1 = p.c + p.w - 3.5 * B, z1 = p.r + p.d - 2.5 * B;
    cratesAt(p.c + p.w * 0.15, z1, 0, C); cratesAt(p.c + p.w * 0.55, z1, 0, C); barrelAt(p.c + p.w * 0.4, z1 + B * 0.5, 0, K); barrelAt(x1 + 1.5 * B, p.r + p.d * 0.3, 0, K, 0.03); cratesAt(x1, p.r + p.d * 0.55, 0, C);
    box(p.c + p.w * 0.75, 0, z1 + B * 0.3, p.c + p.w * 0.75 + 1.5 * B, B * 0.7, z1 + 1.5 * B, C.sack); box(p.c + p.w * 0.75 + B * 0.2, B * 0.7, z1 + B * 0.5, p.c + p.w * 0.75 + 1.3 * B, B * 1.3, z1 + 1.3 * B, C.sack, 0.04);
  }
}
function buildRow(p, H, rule) {                                     // the portales: a row of merchants' houses over one arcade, each its own colour, a balcony to every upper window
  const alongX = p.w >= p.d, n = rule.row.length, len = alongX ? p.w : p.d;
  for (let k = 0; k < n; k++) {
    const g = 0.3, a = g + (len - 2 * g) * k / n, q = alongX ? { ...p, c: p.c + a, w: (len - 2 * g) / n } : { ...p, r: p.r + a, d: (len - 2 * g) / n };   // the row stops short of what stands at either end
    q.along = alongX; q.e = 0.03; buildCivic(q, H * (1 - 0.07 * (k % 2)), { arcade: true, balconies: 'each', wallHex: rule.row[k] });
  }
}
function buildFriary(p, H) {                                        // San Francisco: a white church with a three-bell gable over its front, and its cloister beside it
  const alongX = p.w >= p.d, cw = (alongX ? p.w : p.d) * 0.4;
  const ch = alongX ? { ...p, w: cw, along: false } : { ...p, d: cw, along: true };
  buildCathedral(ch, H, { walls: 'white', base: 'white', plain: true, piers: false, espadana: true, noflip: true });
  const cl = alongX ? { ...p, c: p.c + cw, w: p.w - cw, r: p.r + p.d * 0.25, d: p.d * 0.75 } : { ...p, r: p.r + cw, d: p.d - cw, c: p.c + p.w * 0.25, w: p.w * 0.75 };
  buildConvent(cl, H * 0.7, { garden: true, nobell: true });
}
/* Ruins and works (Daniel, 2026-12-16: they looked the same, a low grey block with a cube on it). They are opposites:
   a ruin is what is left, uneven, sooty and strewn; a works is new, level and tidy, with its scaffold and its stacks. */
function ring(x0, z0, x1, z1, t, seg, each) {                       // walk a wall round a plot in pieces; each(k, side, a, b) gives a piece its height (0: a gap)
  let k = 0;
  const side = (s, a0, a1, put) => { const n = Math.max(1, Math.round((a1 - a0) / seg)); for (let i = 0; i < n; i++, k++) { const a = a0 + (a1 - a0) * i / n, b = a0 + (a1 - a0) * (i + 1) / n, h = each(k, s, i, n); if (h > 0) put(a, b, h, k); } };
  return {
    run(col, jitOf) {
      side(0, x0, x1, (a, b, h, q) => box(a, 0, z1 - t, b, h, z1, col, jitOf(q, h)));        // the street face
      side(1, z0, z1 - t, (a, b, h, q) => box(x1 - t, 0, a, x1, h, b, col, jitOf(q, h)));
      side(2, x0, x1 - t, (a, b, h, q) => box(a, 0, z0, b, h, z0 + t, col, jitOf(q, h)));
      side(3, z0 + t, z1 - t, (a, b, h, q) => box(x0, 0, a, x0 + t, h, b, col, jitOf(q, h)));
    },
  };
}
function strew(x0, z0, x1, z1, n, cols, key) {                      // fallen stones: small blocks of three sizes, placed by the plot's own hash
  for (let k = 0; k < n; k++) {
    const h = hash(key + ':' + k), s = B * (0.5 + (h % 3) * 0.25), x = x0 + ((h >>> 4) % 97) / 97 * Math.max(0.01, x1 - x0 - s), z = z0 + ((h >>> 12) % 89) / 89 * Math.max(0.01, z1 - z0 - s);
    box(x, 0, z, x + s, s * (0.6 + ((h >>> 20) % 3) * 0.3), z + s, cols[h % cols.length], (((h >>> 8) % 5) - 2) * 0.02);
  }
}
const sootMemo = new Map(), sootA = new THREE.Color(), sootB = new THREE.Color();
function sooted(col, k) {                                            // a colour gone part of the way to soot
  const key = col + '|' + k; let v = sootMemo.get(key);
  if (!v) { v = '#' + sootA.set(col).lerp(sootB.set(VOX.props.ruin.soot || '#3a332c'), k).getHexString(); sootMemo.set(key, v); }
  return v;
}
function buildRuin(p, H, rule) {                                    // what is left of a building: its own walls in its own colour, broken; rule.has adds what its picture still shows
  const P = VOX.props.ruin, e = 0.1, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, t = (P.wall_blocks || 1) * B, has = rule.has || [];
  const key = p.sprite + ':' + p.c + ',' + p.r, top = snapB(H * (rule.tall ? 0.95 : 0.8)), was = wasWall(p), col = was || rule.body || '#8f8676', cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;   // its own house's colour; every part of the wall is that colour taken its own share of the way to soot (burn)
  box(x0, 0, z0, x1, B * 0.25, z1, P.floor);                        // the burnt floor
  const front = has.includes('front');
  /* The walls (Daniel, 2026-12-17: "ruins look way too weird just like stacks"). They were pieces half a tile wide,
     each of a height of its own, so a ruin read as a clump of pillars. Now a wall is one broken line: block by
     block its top rises and falls a little at a time, higher at the corners (which stand longest), up to the full
     height at one back corner and down from it like a stair; one breach, the door, soot along the top, window
     holes where the wall is still high enough to have them. Inside: a beam on the floor, a heap where the wall
     came down. (A patch of roof left on the high corner was tried and read as a hat on a post.) */
  const lo = rule.tall ? 0.3 : 0.24, hi = rule.tall ? 0.6 : 0.52, G = P.burn || {};
  const noise = (sd, u) => { const a = Math.floor(u), f = u - a, v0 = hash(key + 'n' + sd + ':' + a) % 100 / 100, v1 = hash(key + 'n' + sd + ':' + (a + 1)) % 100 / 100; return v0 + (v1 - v0) * f * f * (3 - 2 * f); };
  const kc = hash(key) % 3, tallAt = [[[1, 0], [2, 1]], [[2, 0], [3, 0]], [[0, 0], [3, 1]]][kc];   // the back corner that stands: for each wall that meets it, which end
  const bs = 1 + hash(key + 'b') % 3, bu = 0.3 + (hash(key + 'u') % 40) / 100;                       // the breach: never the street face, which has the door
  const sides = [[x0, x1, z1 - t, z1, 1], [z0, z1 - t, x1 - t, x1, 0], [x0, x1 - t, z0, z0 + t, 1], [z0 + t, z1 - t, x0, x0 + t, 0]];   // [from, to, across from, across to, runs along x]
  let heap = null;
  sides.forEach(([a0, a1, c0, c1, ax], sd) => {
    const len = a1 - a0, n = Math.max(1, Math.round(len / B)), end = (tallAt.find(q => q[0] === sd) || [0, -1])[1];
    for (let i = 0; i < n; i++) {
      const u = (i + 0.5) / n, a = a0 + len * i / n, b = a0 + len * (i + 1) / n, de = Math.min(u, 1 - u) * len;
      let h = top * (lo + (hi - lo) * noise(sd, u * len) + 0.16 * Math.max(0, 1 - de / 0.6));
      if (end >= 0) h = Math.max(h, top * 0.9 - Math.abs(u - end) * len * 0.45);                       // down from the standing corner a little at a time: a slope of broken wall, not a spike
      if (front && sd === 0) h = top;                                                               // a church's front stands whole
      else if (sd === 0 && Math.abs(u - 0.5) * len < B) h = 0;                                      // where the door was
      else if (sd === bs && Math.abs(u - bu) * len < 1.6 * B && !(end >= 0 && Math.abs(u - end) * len < 3 * B)) { h = 0; heap = heap || (ax ? [a0 + len * bu, (c0 + c1) / 2] : [(c0 + c1) / 2, a0 + len * bu]); }
      h = Math.min(top, snapB(h));
      if (h < B) continue;
      // Burnt, not only broken (Daniel, 2026-12-17: "look too clean to be ruins"): the whole wall is grimed, in
      // patches more; the upper part is smoked darker, and the broken top is charred.
      const jit = ((hash(key + 'j' + sd + ':' + (i >> 1)) % 5) - 2) * 0.012, cap = h > 2 * B ? B * 0.5 : 0, patch = hash(key + 'p' + sd + ':' + (i >> 2)) % 4 === 0;
      const put = (y0, y1, j, col2) => { if (y1 > y0) { if (ax) box(a, y0, c0, b, y1, c1, col2, j); else box(c0, y0, a, c1, y1, b, col2, j); } };
      const mid = cap ? Math.max(B, snapB((h - cap) * (0.45 + 0.2 * noise(sd + 7, u * len)))) : h;   // each share read from the house's own colour, so a mark keeps its step (Daniel, 2026-12-19)
      put(0, mid, jit, sooted(col, patch ? (G.patch ?? 0.75) : (G.was ?? 0.6)));
      put(mid, h - cap, jit, sooted(col, G.smoked ?? 0.82));
      if (cap) put(h - cap, h, jit, sooted(col, G.charred ?? 1));
      if (sd < 2 && i % 4 === 2 && i < n - 1 && h >= 4.5 * B && !(front && sd === 0)) for (let y = 2 * B; y + 2.5 * B <= h; y += 4 * B) {   // a window hole, on the two faces the eye sees
        if (ax) box(a + B * 0.1, y, c1, b - B * 0.1, y + 1.5 * B, c1 + 0.02, P.soot); else box(c1, y, a + B * 0.1, c1 + 0.02, y + 1.5 * B, b - B * 0.1, P.soot);
        const lick = Math.min(h - cap, y + 3 * B), l0 = y + (1.5 + (G.lick_gap ?? 0.5)) * B;     // where the fire came out of the window and up the wall, a band of wall above the hole so the two do not read as one tall window (studio QA, 2026-12-21)
        if (lick > l0) { if (ax) box(a - B * 0.1, l0, c1, b + B * 0.1, lick, c1 + 0.015, sooted(col, G.lick ?? 0.95)); else box(c1, l0, a - B * 0.1, c1 + 0.015, lick, b + B * 0.1, sooted(col, G.lick ?? 0.95)); }
      }
    }
  });
  if (heap) { const r = 1.5 * B; box(heap[0] - r, 0, heap[1] - r, heap[0] + r, B * 0.75, heap[1] + r, P.rubble[0], -0.03); box(heap[0] - r * 0.55, B * 0.75, heap[1] - r * 0.55, heap[0] + r * 0.55, B * 1.25, heap[1] + r * 0.55, P.rubble[2], 0.02); }   // the wall that came down
  if (x1 - x0 > 6 * B) box(x0 + 2 * B, B * 0.25, cz, x1 - 2 * B, B * 0.75, cz + B * 0.5, P.beam);
  for (let k = 0, n = Math.max(2, Math.round(p.w * p.d * 0.75)); k < n; k++) {                      // charred timbers where the roof came down, lying both ways
    const hk = hash(key + 'c' + k), L = B * (2 + hk % 3), wx = x1 - x0 - 2 * t - L, wz = z1 - z0 - 2 * t - L;
    if (wx <= 0 || wz <= 0) continue;
    const bx = x0 + t + ((hk >>> 4) % 97) / 97 * wx, bz = z0 + t + ((hk >>> 12) % 89) / 89 * wz, y = B * 0.25 + ((hk >>> 20) % 2) * B * 0.3;
    if (hk & 1) box(bx, y, bz, bx + L, y + B * 0.35, bz + B * 0.35, P.beam, ((hk >>> 8) % 3) * 0.03); else box(bx, y, bz, bx + B * 0.35, y + B * 0.35, bz + L, P.beam, ((hk >>> 8) % 3) * 0.03);
  }
  if (front) {                                                      // the bell gable over the front, the door, a round window, soot over the door
    box(cx - 2 * B, top, z1 - t, cx + 2 * B, top + 2.5 * B, z1, col, 0.02); box(cx - B, top + 2.5 * B, z1 - t, cx + B, top + 3.5 * B, z1, col, 0.02);
    for (const d of [-1, 1]) box(cx + d * B - B * 0.4, top + B * 0.5, z1, cx + d * B + B * 0.4, top + 2 * B, z1 + 0.02, P.soot);
    box(cx - B * 0.75, 0, z1, cx + B * 0.75, Math.min(3.5 * B, top * 0.5), z1 + 0.02, P.beam); box(cx - B * 0.5, top * 0.62, z1, cx + B * 0.5, top * 0.62 + B, z1 + 0.02, P.beam);
    box(cx - B, Math.min(3.5 * B, top * 0.5), z1, cx + B, Math.min(3.5 * B, top * 0.5) + B * 1.2, z1 + 0.03, P.soot);
    box(cx - B * 0.2, top + 3.5 * B, z1 - t * 0.7, cx + B * 0.2, top + 5.5 * B, z1 - t * 0.3, P.beam); box(cx - B * 0.8, top + 4.5 * B, z1 - t * 0.7, cx + B * 0.8, top + 4.9 * B, z1 - t * 0.3, P.beam);
  }
  if (has.includes('arches')) for (let k = 0, n = Math.max(2, Math.round((z1 - z0) / (3.5 * B))); k < n; k++) {   // the arcade still standing before the wall that is seen
    const a = z0 + (z1 - z0) * k / n, b = z0 + (z1 - z0) * (k + 1) / n, ah = Math.max(3 * B, snapB(top * (rule.tall ? 0.42 : 0.65))), ax = x1 + B * 0.25;
    box(ax, 0, a, ax + t, ah, a + B * 0.6, col, 0.03); box(ax, 0, b - B * 0.6, ax + t, ah, b, col, 0.03);
    if (hash(key + 'a' + k) % 4) { box(ax, ah, a, ax + t, ah + B, b, col, -0.02); box(ax, ah - B * 0.5, a + B * 0.6, ax + t, ah, a + B * 1.1, col, -0.02); box(ax, ah - B * 0.5, b - B * 1.1, ax + t, ah, b - B * 0.6, col, -0.02); }
  }
  if (has.includes('millstone')) {                                  // the stone still on its bed, the beam that turned it
    const r = Math.min(1.5 * B, (x1 - x0) / 4);
    box(cx - r, B * 0.25, cz - r * 0.6, cx + r, B * 0.9, cz + r * 0.6, P.millstone); box(cx - r * 0.6, B * 0.25, cz - r, cx + r * 0.6, B * 0.9, cz + r, P.millstone);
    box(cx - B * 0.2, B * 0.9, cz - B * 0.2, cx + B * 0.2, 2.5 * B, cz + B * 0.2, P.beam); box(cx - 2.5 * B, 2.1 * B, cz - B * 0.15, cx + 2 * B, 2.4 * B, cz + B * 0.15, P.beam);
  }
  if (has.includes('wheel')) {                                      // the water wheel against the wall that is seen
    const r = Math.min(2 * B, top * 0.45), wx = x1 - 2.5 * B, wz = z1 - B * 0.1;
    box(wx - r * 0.5, 0, wz, wx + r * 0.5, 2 * r, wz + B * 0.5, P.beam, 0.06); box(wx - r, r * 0.5, wz, wx + r, r * 1.5, wz + B * 0.5, P.beam, 0.06); box(wx - r * 0.8, r * 0.2, wz, wx + r * 0.8, r * 1.8, wz + B * 0.5, P.beam, 0.09);
    box(wx - B * 0.25, r - B * 0.25, wz + B * 0.5, wx + B * 0.25, r + B * 0.25, wz + B * 0.6, P.soot);
  }
  strew(x0 + t, z0 + t, x1 - t, z1 - t, Math.round(p.w * p.d * 2.5), P.rubble, key);
  strew(p.c, z1, p.c + p.w, p.r + p.d, Math.round(p.w * 1.5), P.rubble, key + 'f');
}
function buildRuinTower(p, H) {                                     // the boquerón: a squat fort tower, whole but burnt and breached, a gun still on it
  const P = VOX.props.bastion, S = VOX.props.ruin, e = 0.1, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, top = Math.max(6 * B, snapB(H * 0.7)), m = B * 0.5, y = top + B * 0.5, cx = (x0 + x1) / 2;
  box(x0, 0, z0, x1, snapB(top * 0.3), z1, P.brick); box(x0 + m, 0, z0 + m, x1 - m, top, z1 - m, P.stone); box(x0 + m * 0.5, top, z0 + m * 0.5, x1 - m * 0.5, y, z1 - m * 0.5, P.cordon);
  crenels(x0 + m, z0 + m, x1 - m, z1 - m, y, B * 1.25, P.stone); cannonAt(cx, (z0 + z1) / 2, y, false, VOX.props.cannon);
  for (const f of [0.22, 0.78]) { box(x0 + (x1 - x0) * f - B * 0.6, top * 0.45, z1 - m, x0 + (x1 - x0) * f + B * 0.6, top * 0.92, z1 - m + 0.03, S.soot); box(x1 - m, top * 0.5, z0 + (z1 - z0) * f - B * 0.5, x1 - m + 0.03, top * 0.92, z0 + (z1 - z0) * f + B * 0.5, S.soot); }
  box(cx - B, snapB(top * 0.3), z1 - m, cx + B, top * 0.75, z1 - m + 0.04, P.dark); box(cx - B * 0.5, top * 0.75, z1 - m, cx + B * 0.6, top * 0.9, z1 - m + 0.04, P.dark);   // the breach
  strew(cx - 2 * B, z1 - m, cx + 2 * B, z1 + B * 0.2, 8, S.rubble, p.sprite);
}
function buildWreck(p) {                                            // the burnt galley on the sand: a charred hull narrowing to bow and stern, its rail, a mast stump, oars
  const P = VOX.props.ruin, L = lay(p, 0.1), c = L.W / 2, hw = Math.min(L.W * 0.36, 3 * B);
  L.put(0, 0, L.L, L.W, 0, B * 0.15, P.sand);
  for (let i = 0; i < 5; i++) {
    const u0 = L.L * (0.04 + i * 0.184), u1 = u0 + L.L * 0.184 + 0.01, w = hw * [0.5, 0.9, 1, 0.9, 0.55][i], h = B * [2.8, 1.8, 1.6, 1.8, 2.4][i];
    L.put(u0, c - w, u1, c + w, B * 0.15, h, P.hull, (i % 2) * 0.03); L.put(u0, c - w + B * 0.3, u1, c + w - B * 0.3, h, h + 0.02, P.beam, i === 2 ? -0.05 : 0.02);
    L.put(u0, c + w - B * 0.2, u1, c + w, h, h + B * 0.5, P.hull, -0.03); L.put(u0, c - w, u1, c - w + B * 0.2, h, h + B * 0.5, P.hull, -0.03);
  }
  L.put(L.L * 0.45 - B * 0.2, c - B * 0.2, L.L * 0.45 + B * 0.2, c + B * 0.2, 1.5 * B, 4.5 * B, P.beam);
  for (let u = L.L * 0.25; u < L.L * 0.8; u += B * 1.25) L.put(u, c + hw, u + B * 0.2, c + hw + 1.75 * B, B * 0.5, B * 0.7, P.hull, 0.08);
}
function buildBurntShed(p, H) {                                     // the burnt sugar press: charred posts and what beams are left, the rollers on their bed, the pan on its hearth
  const P = VOX.props.ruin, L = lay(p, 0.15), top = Math.max(5 * B, snapB(H * 0.8)), t = B * 0.4;
  L.put(0, 0, L.L, L.W, 0, B * 0.15, P.floor);
  for (const [u, v, f] of [[0, 0, 1], [L.L * 0.62, 0, 1], [0, L.W - t, 0.9], [L.L * 0.62, L.W - t, 0.55]]) L.put(u, v, u + t, v + t, 0, top * f, P.beam);
  L.put(0, 0, L.L * 0.62 + t, t, top - t, top, P.beam, 0.03); L.put(0, 0, t, L.W, top * 0.9 - t, top * 0.9, P.beam, 0.03); L.put(L.L * 0.1, L.W * 0.75, L.L * 0.6, L.W * 0.75 + t, B * 0.15, B * 0.15 + t, P.beam, 0.05);
  L.put(L.L * 0.15, L.W * 0.3, L.L * 0.55, L.W * 0.65, B * 0.15, 1.5 * B, P.hull);
  for (let k = 0; k < 3; k++) { const u = L.L * (0.19 + k * 0.12); L.put(u, L.W * 0.38, u + B * 0.8, L.W * 0.38 + B * 0.8, 1.5 * B, 3.25 * B, P.iron, k % 2 * 0.04); }
  L.put(L.L * 0.7, L.W * 0.5, L.L * 0.95, L.W * 0.9, B * 0.15, 1.5 * B, VOX.props.bastion.brick); L.put(L.L * 0.72, L.W * 0.54, L.L * 0.93, L.W * 0.86, 1.5 * B, 1.9 * B, P.copper);
}
function scaffold(x0, z0, x1, z1, top, P) {                         // poles at the corners and along the long side, a plank deck every three blocks
  const pw = B * 0.5, alongX = (x1 - x0) >= (z1 - z0), n = Math.max(1, Math.round((alongX ? x1 - x0 : z1 - z0) / (3 * B)));
  for (let i = 0; i <= n; i++) for (const far of [0, 1]) {
    const a = i / n, x = alongX ? x0 + (x1 - x0 - pw) * a : (far ? x1 - pw : x0), z = alongX ? (far ? z1 - pw : z0) : z0 + (z1 - z0 - pw) * a;
    box(x, 0, z, x + pw, top + B, z + pw, P.pole, (i % 2) * 0.03);
  }
  for (let y = 3 * B; y <= top + 1e-6; y += 3 * B) box(x0, y, z0, x1, y + B * 0.25, z1, P.plank, ((y / B) % 2) * 0.03);
}
function buildScaffold(p, H) {
  const P = VOX.props.scaffold, e = 0.15;
  scaffold(p.c + e, p.r + e, p.c + p.w - e, p.r + p.d - e, clampH(H, P), P);
}
function stack(x0, z0, x1, z1, P, timber) {                         // stone in a stepped pile, or timber laid in courses crossing each other
  if (timber) { for (let y = 0; y < 3; y++) { const m = y * B * 0.25; box(x0 + m, y * B * 0.5, z0 + m, x1 - m, (y + 1) * B * 0.5, z1 - m, P.timber, (y % 2) * 0.05 - 0.02); } return; }
  for (let y = 0; y < 3; y++) { const m = y * B * 0.75; if (x1 - x0 - 2 * m < B || z1 - z0 - 2 * m < B) break; box(x0 + m, y * B, z0 + m, x1 - m, (y + 1) * B, z1 - m, P.stone, (y % 2) * 0.04 - 0.02); }
}
function buildStack(p, H, rule = {}) {                              // with 'sledge', cut stone on the sledge it came on. Without, a builder's store: stone, timber, a barrel of lime, tiles
  const P = VOX.props.stack, e = 0.15, alongX = p.w >= p.d, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, mx = (x0 + x1) / 2, mz = (z0 + z1) / 2, g = B * 0.4;
  if (rule.sledge) {
    const a0 = alongX ? x0 : z0, a1 = alongX ? x1 : z1, put = (u0, v0, u1, v1, y0, y1, c, j) => alongX ? box(u0, y0, mz + v0, u1, y1, mz + v1, c, j) : box(mx + v0, y0, u0, mx + v1, y1, u1, c, j);
    for (const d of [-1, 1]) put(a0, d * B - B * 0.15, a1, d * B + B * 0.15, 0, B * 0.35, P.timber, -0.05);
    for (let u = a0 + B * 0.4; u < a1 - B * 0.5; u += B * 1.2) put(u, -1.25 * B, u + B * 0.4, 1.25 * B, B * 0.35, B * 0.5, P.timber);
    for (let k = 0; k < 2; k++) for (let i = 0; i < 2; i++) for (const d of [-1, 0]) put(a0 + B * (0.8 + k * 1.3) + i * B * 0.3, d * B * 1.1 + B * 0.05, a0 + B * (2 + k * 1.3) - i * B * 0.2, d * B * 1.1 + B * 1.05, B * 0.5 + i * B, B * 0.5 + (i + 1) * B - 0.03, P.stone, ((k + i + d) % 2) * 0.05);
    return;
  }
  const B4 = VOX.props.barrels;
  if (alongX) { stack(x0, z0, mx - g, z1 - B, P, false); stack(mx + g, z0, x1, mz, P, true); barrelAt(mx + g, mz + g, 0, B4); for (let i = 0; i < 2; i++) box(x0 + i * B * 0.2, i * B * 0.5, z1 - B * 0.8, mx - g - i * B * 0.2, (i + 1) * B * 0.5, z1, VOX.roofs.tile, -0.04 * i); }
  else { stack(x0, z0, x1, mz - g - B, P, false); stack(x0, mz + g, mx, z1, P, true); barrelAt(mx + g * 0.5, mz + g, 0, B4); for (let i = 0; i < 2; i++) box(x0 + i * B * 0.2, i * B * 0.5, mz - g - B * 0.8, x1 - i * B * 0.2, (i + 1) * B * 0.5, mz - g, VOX.roofs.tile, -0.04 * i); }
}
function buildRubble(p, H, rule = {}) {                             // with 'heap', what fell: a pile as high as it is wide, charred beams across it, tiles at its foot. Without, a cleared plot staked out
  const P = VOX.props.rubble, e = 0.08, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, key = p.sprite + p.c + ',' + p.r;
  box(x0, 0, z0, x1, B * 0.25, z1, P.ground);
  if (rule.heap) {
    const r = Math.min(x1 - x0, z1 - z0) / 2 - B * 0.5, R = VOX.props.ruin;
    for (let i = 0; i < 5; i++) { const q = r * (1 - i * 0.2), dx = ((hash(key + i) % 5) - 2) * 0.03; box(cx - q + dx, B * 0.25 + i * B * 0.7, cz - q * 0.85, cx + q + dx, B * 0.25 + (i + 1) * B * 0.7, cz + q * 0.85, P.stone[i % P.stone.length], (i % 2) * 0.05); }
    box(cx - r * 1.1, B * 2, cz - B * 0.2, cx + r * 0.9, B * 2.4, cz + B * 0.2, R.beam); box(cx - B * 0.2, B * 1.4, cz - r, cx + B * 0.2, B * 1.8, cz + r * 1.05, R.beam, 0.04); box(cx + r * 0.2, B * 0.25, cz + r * 0.3, cx + r * 0.2 + B * 0.4, B * 3.6, cz + r * 0.3 + B * 0.4, R.beam, 0.02);
    for (let k = 0; k < 5; k++) { const h = hash(key + 't' + k), x = x0 + B * 0.3 + (h % 83) / 83 * (x1 - x0 - B), z = z1 - B * (0.6 + (h >>> 8) % 3 * 0.5); box(x, B * 0.25, z, x + B * 0.6, B * 0.5, z + B * 0.45, VOX.roofs.tile, ((h >>> 4) % 3 - 1) * 0.04); }
    strew(x0, z0, x1, z1, Math.round(p.w * p.d * 6), P.stone, key);
  } else {
    for (const [x, z] of [[x0, z0], [x1 - B * 0.3, z0], [x0, z1 - B * 0.3], [x1 - B * 0.3, z1 - B * 0.3]]) box(x, 0, z, x + B * 0.3, B * 1.5, z + B * 0.3, VOX.props.fence.wood);   // the plot staked out, a cord between the stakes
    box(x0, B * 1.1, z1 - B * 0.2, x1, B * 1.2, z1 - B * 0.1, VOX.props.crane.rope); box(x1 - B * 0.2, B * 1.1, z0, x1 - B * 0.1, B * 1.2, z1, VOX.props.crane.rope);
    strew(x0, z0, x1, z1, Math.round(p.w * p.d * 1.2), P.stone, key);
  }
}
function buildWorks(p, H, rule) {                                   // a building going up: its walls in its own colour at their full height, the roof in bare rafters, a scaffold with its decks, materials by
  const P = VOX.props.works, e = 0.1, alongX = p.w >= p.d, t = (P.wall_blocks || 1) * B, col = wasWall(p) || rule.body || '#d8ccb0';   // its walls in the colour the building will have
  box(p.c + e, 0, p.r + e, p.c + p.w - e, B * 0.25, p.r + p.d - e, P.ground);
  const sc = 2 * B, x0 = p.c + e + (alongX ? 0 : sc), x1 = p.c + p.w - e, z0 = p.r + e + (alongX ? sc : 0), z1 = p.r + p.d - e - 2.5 * B, cx = (x0 + x1) / 2;
  const top = Math.max(4 * B, snapB(H * 0.6)), F = lay({ c: x0, r: z0, w: x1 - x0, d: z1 - z0 }, 0), rw = { wood: P.timber };
  if (rule.frame) {                                                 // a house of poles: posts, plates, rafters, cane walls half up, thatch begun at one end
    const n = Math.max(1, Math.round(F.L / (3 * B))), pw = B * 0.4;
    for (let k = 0; k <= n; k++) for (const v of [0, F.W - pw]) { const u = (F.L - pw) * k / n; F.put(u, v, u + pw, v + pw, 0, top, P.pole); }
    F.put(0, 0, F.L, pw, top - pw, top, P.pole, -0.04); F.put(0, F.W - pw, F.L, F.W, top - pw, top, P.pole, -0.04);
    F.put(0, 0, F.L * 0.5, B * 0.3, 0, top * 0.55, col); F.put(0, 0, B * 0.3, F.W, 0, top * 0.55, col, 0.02); F.put(0, F.W - B * 0.3, F.L * 0.35, F.W, 0, top * 0.55, col);
    raftersOn(F, 0, 0, F.L, F.W, top, rw, null);
    if (rule.thatch) roofOn(F, 0, 0, F.L * 0.45, F.W, top, { col: VOX.roofs.thatch });
    stack(p.c + e, z1 + B * 0.5, p.c + e + 3 * B, p.r + p.d - e, P, true);
    return;
  }
  ring(x0, z0, x1, z1, t, 2 * B, (k, s, i, n) => (s === 1 && i === 0 ? Math.max(B, top - 2 * B) : top)).run(col, q => (q % 2) * 0.015);   // one corner a course short
  box(x0 + B, top, z0 + B, x1 - B, top + 0.03, z1 - B, VOX.props.cathedral.dark); box(cx - B * 0.6, 0, z1, cx + B * 0.6, Math.min(2.5 * B, top * 0.6), z1 + 0.02, VOX.props.cathedral.dark);   // open to the sky; the doorway
  const dk = VOX.props.cathedral.dark;
  for (const d of [-1, 1]) if (x1 - x0 > 7 * B) box(cx + d * (x1 - x0) * 0.3 - B * 0.4, top * 0.4, z1, cx + d * (x1 - x0) * 0.3 + B * 0.4, top * 0.4 + 1.5 * B, z1 + 0.02, dk);
  if (rule.arches) for (let k = 0, n = Math.max(2, Math.round((z1 - z0) / (3 * B))); k < n; k++) { const a = z0 + (z1 - z0) * (k + 0.2) / n, b = z0 + (z1 - z0) * (k + 0.8) / n; box(x1, 0, a, x1 + 0.02, top * 0.55, b, dk); box(x1, top * 0.55, a + B * 0.3, x1 + 0.02, top * 0.55 + B * 0.4, b - B * 0.3, dk); }
  raftersOn(F, 0, 0, F.L, F.W, top, rw, col);
  if (rule.half) roofOn(F, 0, 0, F.L * 0.45, F.W, top, {});          // the tilers have begun at one end
  if (rule.bell) { const gw = Math.min((x1 - x0) / 2, 3 * B); box(x0, top, z1 - t, x1, top + B, z1, col, 0.02); box(cx - gw, top + B, z1 - t, cx + gw, top + 3.5 * B, z1, col, 0.02); box(cx - gw * 0.5, top + 3.5 * B, z1 - t, cx + gw * 0.5, top + 4.5 * B, z1, col, 0.02); for (const d of [-1, 1]) box(cx + d * gw * 0.5 - B * 0.4, top + 1.5 * B, z1, cx + d * gw * 0.5 + B * 0.4, top + 3 * B, z1 + 0.02, dk); }
  if (alongX) scaffold(x0, p.r + e, x1, z0, top, P); else scaffold(p.c + e, z0, x0, z1, top, P);
  const w = Math.min(3 * B, (x1 - (p.c + e)) / 2 - B * 0.5);         // cut stone, and tiles waiting, on the street side
  stack(p.c + e, z1 + B * 0.5, p.c + e + w, p.r + p.d - e, P, false);
  for (let i = 0; i < 2; i++) box(x1 - w + i * B * 0.3, i * B * 0.6, z1 + B * 0.6, x1 - i * B * 0.3, (i + 1) * B * 0.6, p.r + p.d - e - B * 0.2, VOX.roofs.tile, -0.04 * i);
}
/* First cuts of the landmarks, the defences and the harbour (plan step 2.3; Daniel, 2026-12-16: "sheet 3 looks like
   just boxes and 6 are all basically the same"). No concept picture is approved for these: they go by the 2D sprite's
   size and by what each kind of building is known for. Which sprite takes which shape, and with what (towers, a bell
   gable, an arcade), is in kinds.rules; sizes and colours under props. */
function lay(p, e, flip) {                                          // a plot seen along its long side: u runs along it, v across. v = W is a face the camera sees, and so is u = L. p.along and p.e override; flip mirrors v
  if (p.e != null) e = p.e;
  const alongX = p.along != null ? p.along : p.w >= p.d, x0 = p.c + e, z0 = p.r + e, L = (alongX ? p.w : p.d) - 2 * e, W = (alongX ? p.d : p.w) - 2 * e;
  const w = (u0, v0, u1, v1) => { const a = flip ? W - v1 : v0, b = flip ? W - v0 : v1; return alongX ? [x0 + u0, z0 + a, x0 + u1, z0 + b] : [x0 + a, z0 + u0, x0 + b, z0 + u1]; };
  return { alongX, L, W, w, put(u0, v0, u1, v1, y0, y1, col, jit) { const q = w(u0, v0, u1, v1); box(q[0], y0, q[1], q[2], y1, q[3], col, jit); } };
}
function crenels(x0, z0, x1, z1, y, h, col, t = B) {                // merlons round a top, one block in two
  for (let x = x0; x < x1 - 1e-6; x += 2 * B) { const b = Math.min(x1, x + B); box(x, y, z0, b, y + h, z0 + t, col); box(x, y, z1 - t, b, y + h, z1, col); }
  for (let z = z0; z < z1 - 1e-6; z += 2 * B) { const b = Math.min(z1, z + B); box(x0, y, z, x0 + t, y + h, b, col); box(x1 - t, y, z, x1, y + h, b, col); }
}
function battered(x0, z0, x1, z1, H, P) {                           // a fort's wall leans in: three courses, each half a block narrower, and a cordon under the parapet
  const m = B * 0.5, h1 = snapB(H * 0.35), h2 = snapB(H * 0.7);
  box(x0, 0, z0, x1, h1, z1, P.stone, -0.04); box(x0 + m, h1, z0 + m, x1 - m, h2, z1 - m, P.stone, -0.02); box(x0 + 2 * m, h2, z0 + 2 * m, x1 - 2 * m, H, z1 - 2 * m, P.stone);
  box(x0 + m, H, z0 + m, x1 - m, H + B * 0.5, z1 - m, P.cordon);
  return [x0 + m, z0 + m, x1 - m, z1 - m];
}
function garitaAt(cx, cz, y, P) {                                   // the sentry box: a corbel, a little room with a slit, a domed cap
  box(cx - B * 0.75, y - B, cz - B * 0.75, cx + B * 0.75, y, cz + B * 0.75, P.cordon);
  box(cx - B, y, cz - B, cx + B, y + 3 * B, cz + B, P.garita);
  box(cx - B * 0.25, y + B, cz + B, cx + B * 0.25, y + 2.25 * B, cz + B + 0.02, P.dark); box(cx + B, y + B, cz - B * 0.25, cx + B + 0.02, y + 2.25 * B, cz + B * 0.25, P.dark); box(cx - B * 0.25, y + B, cz - B - 0.02, cx + B * 0.25, y + 2.25 * B, cz - B, P.dark); box(cx - B - 0.02, y + B, cz - B * 0.25, cx - B, y + 2.25 * B, cz + B * 0.25, P.dark);   // a slit each side: a bastion may point any way
  box(cx - B * 1.25, y + 3 * B, cz - B * 1.25, cx + B * 1.25, y + 3.5 * B, cz + B * 1.25, P.cordon);
  box(cx - B * 0.75, y + 3.5 * B, cz - B * 0.75, cx + B * 0.75, y + 4.25 * B, cz + B * 0.75, P.cap); box(cx - B * 0.25, y + 4.25 * B, cz - B * 0.25, cx + B * 0.25, y + 5 * B, cz + B * 0.25, P.cap, -0.04);
}
function cannonAt(cx, cz, y, alongX, P, dir = 1) {                  // a carriage, two wheels, a dark barrel pointing up the axis (dir -1: down it)
  const put = (u0, v0, u1, v1, y0, y1, col) => (dir < 0 && ([u0, u1] = [-u1, -u0]), alongX) ? box(cx + u0, y + y0, cz + v0, cx + u1, y + y1, cz + v1, col) : box(cx + v0, y + y0, cz + u0, cx + v1, y + y1, cz + u1, col);
  put(-B, -B * 0.5, B * 0.75, B * 0.5, B * 0.25, B * 0.75, P.carriage);
  put(-B * 0.25, -B * 0.75, B * 0.5, -B * 0.5, 0, B * 0.75, P.wheel); put(-B * 0.25, B * 0.5, B * 0.5, B * 0.75, 0, B * 0.75, P.wheel);
  put(-B * 0.75, -B * 0.25, B * 1.75, B * 0.25, B * 0.75, B * 1.25, P.barrel);
}
function buildBastion(p, H, rule) {                                 // a bastion: an arrowhead of tall leaning wall, its point toward the eye, shoulders behind it, a narrow gorge at the back; a gun platform, merlons
  const P = VOX.props.bastion, bl = bastionOnLine(p);
  if (bl) {                                                         // on a corner of the wall's line its body is the line's (wallLineGeometry): here its guns and its sentry box
    const t = offsetPoly(bl.base, bl.lean.map(l => l * (bl.S.nc - 1) * bl.S.s)), y = bl.S.nc * B, G = VOX.props.cannon;
    for (const [a, b] of [[t[1], t[2]], [t[2], t[3]]]) {             // a gun behind each face, pointing out along the nearer axis
      const L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, nx = (b[1] - a[1]) / L, nz = -(b[0] - a[0]) / L, sg = nx * bl.m[0] + nz * bl.m[1] < 0 ? -1 : 1;
      const ox = nx * sg, oz = nz * sg, along = Math.abs(ox) >= Math.abs(oz);
      cannonAt((a[0] + b[0]) / 2 - ox * 3 * B, (a[1] + b[1]) / 2 - oz * 3 * B, y, along, G, along ? Math.sign(ox) : Math.sign(oz));
    }
    if (rule.garita) garitaAt(t[2][0] - bl.m[0] * 1.5 * B, t[2][1] - bl.m[1] * 1.5 * B, y + B, P);
    return;
  }
  const e = 0.05, x0 = p.c + e, z0 = p.r + e, N = 8, cs = (Math.min(p.w, p.d) - 2 * e) / N, top = clampH(H * (P.rise || 0.85), P), y = top + B * 0.5, ph = B * 1.25, m = B * 0.4;
  const inC = (i, j) => i >= 0 && j >= 0 && i < N && j < N && i + j >= 2 && Math.abs(i - j) <= (i + j >= N - 1 ? Math.min(4, 2 * N - 2 - i - j) : 2);
  for (let i = 0; i < N; i++) for (let j = 0; j < N; j++) if (inC(i, j)) {
    const a = x0 + i * cs, c = z0 + j * cs, b = a + cs, d = c + cs;
    box(a - m, 0, c - m, b + m, snapB(top * 0.35), d + m, P.stone, -0.05); box(a - m * 0.5, 0, c - m * 0.5, b + m * 0.5, snapB(top * 0.7), d + m * 0.5, P.stone, -0.025);   // the lean, in two steps
    box(a, 0, c, b, top, d, P.stone); box(a - m * 0.5, top, c - m * 0.5, b + m * 0.5, y, d + m * 0.5, P.cordon); box(a, y, c, b, y + 0.02, d, P.floor);
    const mer = (i + j) % 2 === 0;
    if (!inC(i + 1, j) && mer) box(b - B * 0.75, y, c, b, y + ph, d - cs * 0.35, P.stone);
    if (!inC(i, j + 1) && mer) box(a, y, d - B * 0.75, b - cs * 0.35, y + ph, d, P.stone);
    if (!inC(i - 1, j) && !mer) box(a, y, c, a + B * 0.75, y + ph, d - cs * 0.35, P.stone);
    if (!inC(i, j - 1) && !mer) box(a, y, c, b - cs * 0.35, y + ph, c + B * 0.75, P.stone);
  }
  const G = VOX.props.cannon, mid = N / 2;
  cannonAt(x0 + (mid + 0.5) * cs, z0 + (mid + 1.2) * cs, y, false, G); cannonAt(x0 + (mid + 1.2) * cs, z0 + (mid + 0.5) * cs, y, true, G);
  if (rule.garita) garitaAt(x0 + (N - 0.5) * cs, z0 + (N - 0.5) * cs, y + B * 0.5, P);
}
function buildGarita(p, H) {                                        // a sentry box standing alone, on a stub of wall
  const P = VOX.props.bastion, cx = p.c + p.w / 2, cz = p.r + p.d / 2, y = Math.max(2 * B, snapB(H * 0.35));
  box(cx - 1.5 * B, 0, cz - 1.5 * B, cx + 1.5 * B, y - B, cz + 1.5 * B, P.stone, -0.03); garitaAt(cx, cz, y, P);
  box(cx - 2 * B, 0, cz - B * 0.5, cx - B, y - B * 0.5, cz + B * 0.5, P.stone, -0.05); box(cx - B * 0.5, 0, cz - 2 * B, cx + B * 0.5, y - B * 0.5, cz - B, P.stone, -0.05);   // the stubs of the wall it stood on
}
function buildTower(p, H) {                                         // the torreón: a leaning foot, a shaft with slits, a wider head with merlons
  const P = VOX.props.bastion, e = 0.15, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, top = snapB(H * 0.85), m = B * 0.5;
  box(x0, 0, z0, x1, snapB(top * 0.25), z1, P.stone, -0.04); box(x0 + m, 0, z0 + m, x1 - m, top, z1 - m, P.stone);
  for (const yy of [0.45, 0.7]) { box((x0 + x1) / 2 - B * 0.25, top * yy, z1 - m, (x0 + x1) / 2 + B * 0.25, top * yy + 1.5 * B, z1 - m + 0.02, P.dark); box(x1 - m, top * yy, (z0 + z1) / 2 - B * 0.25, x1 - m + 0.02, top * yy + 1.5 * B, (z0 + z1) / 2 + B * 0.25, P.dark); }
  box(x0, top, z0, x1, top + B, z1, P.cordon); crenels(x0, z0, x1, z1, top + B, B, P.stone);
}
function buildGate(p, H, rule = {}) {                               // a city gate: the wall, a round-headed way through it with its doors, merlons; a tower either side and a bell between, if the rule says
  p = gateSpan(p);                                                  // on the wall's line: across the whole wall
  const P = VOX.props.bastion, L = lay(p, 0.02), top = snapB(H * 0.6), m = L.L / 2, aw = Math.min(2 * B, L.L / 4), ah = snapB(top * 0.62);
  L.put(0, B * 0.5, L.L, L.W - B * 0.5, 0, top, P.stone); L.put(0, 0, L.L, L.W, 0, B, P.stone, -0.04);
  for (const [v0, v1] of [[L.W - B * 0.5, L.W - B * 0.5 + 0.03], [B * 0.5 - 0.03, B * 0.5]]) {   // the arch: the opening narrows in three steps to its crown
    L.put(m - aw, v0, m + aw, v1, 0, ah - B, P.dark); L.put(m - aw + B * 0.25, v0, m + aw - B * 0.25, v1, ah - B, ah - B * 0.5, P.dark);
    L.put(m - aw + B * 0.6, v0, m + aw - B * 0.6, v1, ah - B * 0.5, ah, P.dark); L.put(m - aw + B * 1.1, v0, m + aw - B * 1.1, v1, ah, ah + B * 0.3, P.dark);
  }
  L.put(m - aw + B * 0.15, L.W - B * 0.5 + 0.03, m - B * 0.1, L.W - B * 0.5 + 0.05, 0, ah - B * 1.25, VOX.props.cathedral.door); L.put(m + B * 0.1, L.W - B * 0.5 + 0.03, m + aw - B * 0.15, L.W - B * 0.5 + 0.05, 0, ah - B * 1.25, VOX.props.cathedral.door);   // the two leaves of the door
  L.put(m - aw - B, L.W - B * 0.5, m - aw, L.W, 0, ah + B, P.cordon); L.put(m + aw, L.W - B * 0.5, m + aw + B, L.W, 0, ah + B, P.cordon);
  L.put(m - aw - 1.5 * B, L.W - B * 0.5, m + aw + 1.5 * B, L.W + B * 0.25, ah + B, ah + 1.5 * B, P.cordon);
  if (rule.unfinished) { for (let k = 0, n = Math.max(3, Math.round(L.L / (2 * B))); k < n; k++) L.put(L.L * k / n, B * 0.5, L.L * (k + 1) / n, L.W - B * 0.5, top, top + 0.02 + B * [0, 1.5, 0.5, 2.5, 1][(hash(p.sprite) + k) % 5], P.stone, 0.02 * (k % 2)); }
  else { L.put(0, B * 0.5, L.L, L.W - B * 0.5, top, top + B * 0.5, P.cordon); const q = L.w(0, B * 0.5, L.L, L.W - B * 0.5); crenels(q[0], q[1], q[2], q[3], top + B * 0.5, B, P.stone); }
  if (rule.towers) {
    const tw = Math.min(3 * B, L.L * 0.3), th = top + 3 * B;
    for (const a of [0, L.L - tw]) {
      L.put(a, 0, a + tw, L.W, 0, th, P.stone, 0.02); L.put(a - B * 0.25, -B * 0.25, a + tw + B * 0.25, L.W + B * 0.25, th, th + B * 0.5, P.cordon);
      const t = L.w(a, 0, a + tw, L.W); crenels(t[0], t[1], t[2], t[3], th + B * 0.5, B, P.stone); L.put(a + tw / 2 - B * 0.25, L.W, a + tw / 2 + B * 0.25, L.W + 0.02, top + B * 0.5, top + 2 * B, P.dark);
    }
    L.put(m - B, L.W - B, m + B, L.W - B * 0.5, top, top + 3 * B, P.stone, 0.03); L.put(m - B * 0.4, L.W - B * 0.5, m + B * 0.4, L.W - B * 0.5 + 0.02, top + B, top + 2.4 * B, P.dark);   // the bell gable between them
  } else if (!rule.unfinished) { L.put(m - aw - B, L.W / 2 - B, m + aw + B, L.W / 2 + B, top, top + 2 * B, P.stone, 0.03); L.put(m - aw, L.W / 2 - B, m + aw, L.W / 2 + B, top + 2 * B, top + 3 * B, P.stone, 0.03); }
  if (rule.scaffold) for (const a of [0, L.L - 3 * B]) { const t = L.w(a, L.W - B * 0.25, a + 3 * B, L.W + 1.25 * B); scaffold(t[0], t[1], t[2], t[3], top, VOX.props.scaffold); }
}
function buildRampart(p, H, rule = {}) {                                       // a length of wall: a leaning foot, a walk, merlons on both edges
  const P = VOX.props.bastion, x0 = p.c, x1 = p.c + p.w, z0 = p.r + 0.02, z1 = p.r + p.d - 0.02, top = clampH(H * (P.rise || 0.6), P), alongX = p.w >= p.d, m = B * 0.5;
  if (alongX) { box(x0, 0, z0, x1, snapB(top * 0.4), z1, P.stone, -0.04); box(x0, 0, z0 + m, x1, top, z1 - m, P.stone); for (let x = x0; x < x1 - 1e-6; x += 2 * B) { box(x, top, z0 + m, x + B, top + B, z0 + m + B, P.stone); box(x, top, z1 - m - B, x + B, top + B, z1 - m, P.stone); } }
  else { box(x0 + 0.02, 0, z0, x1 - 0.02, snapB(top * 0.4), z1, P.stone, -0.04); box(x0 + m, 0, z0, x1 - m, top, z1, P.stone); for (let z = z0; z < z1 - 1e-6; z += 2 * B) { box(x0 + m, top, z, x0 + m + B, top + B, z + B, P.stone); box(x1 - m - B, top, z, x1 - m, top + B, z + B, P.stone); } }
  if (rule.walk) { if (alongX) box(x0, top, z0 + m + B, x1, top + B * 0.15, z1 - m - B, VOX.props.quay.plank); else box(x0 + m + B, top, z0, x1 - m - B, top + B * 0.15, z1, VOX.props.quay.plank); }   // the wooden walk
}
/* The city wall along its line (plan B2, the harbour and wall concept, approved 2026-12-21): MAP.walls, the rings the 2D view
   draws, carried here in their own mesh along each side at its true angle, mitred at the corners as the 2D view's wallRing.
   Its section is the concept's, in the bastions' stone (never the picture's salmon): on the outside 'courses' courses each
   a block high and set back 'step' blocks, a parapet a block high and thick at the outer edge, the walk behind it, the
   inside sheer; 'thick_tiles' across, as the 2D wall (WALL_T). Laid on the block grid it was a saw-tooth on every slanting side (tried 2026-12-21, two ways); the section
   stays in blocks, only its line is free. It stops where a gate or fort stands and at a bastion's flanks, and on the 1586 start it draws
   only the stretches the simulation has built (MAP.wall_runs, fractions of each ring's length, as the 2D view reads them).
   Only a map drawn from a plan (the real map) has a wall line; a generated map lays its wall as sections, and a section
   placed on the line (the 1586 picture's) is kept like a bastion. */
const WALL_KEEP = new Set(['bastion', 'gate', 'castle', 'tower', 'garita', 'battery', 'rampart']);
let wallMesh = null;
function worksFrac(p) {                                           // a piece of the wall still going up (the 1586 layer: cimientos, a_medio_alzar): the share of its height standing, as the 2D view cuts its picture
  const F = (VOX.props.bastion || {}).works_frac || {};
  return p.stage && F[p.stage] != null ? F[p.stage] : null;
}
function risingCut(p, nb) {                                        // cut what a shape just built down to that share: nothing above, no guns, no sentry box, no torch
  const f = worksFrac(p); if (f == null || boxes.length <= nb) return false;
  let top = 0; for (let i = nb; i < boxes.length; i++) top = Math.max(top, boxes[i][4]);
  const cap = Math.max(B, snapB(top * f)), keep = [];
  for (let i = nb; i < boxes.length; i++) { const b = boxes[i]; if (b[1] < cap - 1e-6) { if (b[4] > cap) b[4] = cap; keep.push(b); } }
  boxes.length = nb; for (const b of keep) boxes.push(b);
  return true;
}
function wallSection() {                                           // the section, as columns side by side from the inside out: [t0, t1, height, top colour, tone] (t outward from the line)
  const P = VOX.props.bastion, W = P.line || {}, nc = W.courses || 6, s = (W.step == null ? 0.5 : W.step) * B, half = (W.thick_tiles || 2) * VS / 2;
  const pin = half - (nc - 1) * s - B, top = (nc + 1) * B;           // the parapet stands on the top course, at the outer edge; the walk behind it
  const cols = [[-half, pin, nc * B, P.floor, 0], [pin, pin + B, top, P.stone, 0.02]];
  for (let k = nc - 2; k >= 0; k--) cols.push([half - (k + 1) * s, half - k * s, (k + 1) * B, P.stone, k % 2 ? -0.03 : 0]);
  return { P, W, nc, s, half, top, cols };
}
function wallRings() {                                             // the line's rings: points, outward normals, mitres, lengths (once a map)
  if (wallRings.of === MAP.walls) return wallRings.v;
  wallRings.of = MAP.walls;
  return (wallRings.v = (MAP.walls || []).map(poly => {
    const n = poly.length, pt = poly.map(q => [q[0] * VS, q[1] * VS]);
    let area = 0; for (let i = 0; i < n; i++) { const a = pt[i], b = pt[(i + 1) % n]; area += a[0] * b[1] - b[0] * a[1]; }
    const sgn = area > 0 ? 1 : -1, norm = [], cum = [0];
    for (let i = 0; i < n; i++) { const a = pt[i], b = pt[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1; norm.push([sgn * (b[1] - a[1]) / L, -sgn * (b[0] - a[0]) / L]); cum.push(cum[i] + L); }
    const mit = pt.map((p, i) => { const n1 = norm[(i + n - 1) % n], n2 = norm[i], k = 1 / (1 + n1[0] * n2[0] + n1[1] * n2[1]); return [(n1[0] + n2[0]) * k, (n1[1] + n2[1]) * k]; });   // the mitred offset of one unit outward
    return { n, pt, norm, cum, mit };
  }));
}
function offsetPoly(pl, d) {                                       // a convex polygon with each side moved inward by its own distance
  const n = pl.length, cw = pl.reduce((s, a, i) => { const b = pl[(i + 1) % n]; return s + a[0] * b[1] - b[0] * a[1]; }, 0) < 0 ? -1 : 1;
  const ln = pl.map((a, i) => { const b = pl[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1, u = [(b[0] - a[0]) / L, (b[1] - a[1]) / L], nin = [-u[1] * cw, u[0] * cw]; return { p: [a[0] + nin[0] * d[i], a[1] + nin[1] * d[i]], u }; });
  return pl.map((_, i) => {
    const A = ln[(i + n - 1) % n], C = ln[i], den = A.u[0] * C.u[1] - A.u[1] * C.u[0];
    if (Math.abs(den) < 1e-9) return C.p;
    const t = ((C.p[0] - A.p[0]) * C.u[1] - (C.p[1] - A.p[1]) * C.u[0]) / den;
    return [A.p[0] + A.u[0] * t, A.p[1] + A.u[1] * t];
  });
}
/* A bastion that stands on a corner of the wall's line (all the real map's do) is drawn with the line, in its courses, as
   the concept's: pointed outward along the corner's bisector. Its plan: the gorge across the corner's inside, a flank out
   from each curtain at 'gorge' tiles from the corner, 'flank' tiles past the wall's face, two faces meeting 'salient'
   tiles out. The faces lean in the wall's courses, the flanks and gorge stand sheer (the curtain meets them flush). */
function bastionOnLine(p) {
  const P = VOX.props.bastion; if (!P.line || !(MAP.walls || []).length) return null;
  const cx = p.c + p.w / 2, cz = p.r + p.d / 2, rings = wallRings();
  for (let pi = 0; pi < rings.length; pi++) {
    const R = rings[pi], n = R.n; if (n < 3) continue;
    for (let i = 0; i < n; i++) {
      const V = R.pt[i]; if (Math.hypot(V[0] - cx, V[1] - cz) > 0.5) continue;
      const S = wallSection(), W = S.W, at = (q, u, k) => [q[0] + u[0] * k, q[1] + u[1] * k];
      const unit = q => { const L = Math.hypot(q[0] - V[0], q[1] - V[1]) || 1; return [(q[0] - V[0]) / L, (q[1] - V[1]) / L]; };
      const a1 = unit(R.pt[(i + n - 1) % n]), a2 = unit(R.pt[(i + 1) % n]), n1 = R.norm[(i + n - 1) % n], n2 = R.norm[i];
      const ml = Math.hypot(R.mit[i][0], R.mit[i][1]) || 1, m = [R.mit[i][0] / ml, R.mit[i][1] / ml];
      const g = W.gorge || 1.6, f = S.half + (W.flank == null ? 0.9 : W.flank), G1 = at(V, a1, g), G2 = at(V, a2, g);
      const base = [at(G1, n1, -S.half), at(G1, n1, f), at(V, m, W.salient || 3.5), at(G2, n2, f), at(G2, n2, -S.half)];
      return { ring: pi, vertex: i, g, m, base, S, lean: [0, 1, 1, 0, 0], fl: [[G1, n1, a1], [G2, n2, a2]], frac: worksFrac(p) };   // sides: flank, face, face, flank, gorge
    }
  }
  return null;
}
function gateSpan(p) {                                            // a gatehouse beside the wall's line (its edge on it, as the map lays them) stands across the whole wall: its footprint carried over the line by the wall's half thickness, so the wall ends at its sides (Daniel, 2026-12-21: the gap either side of the harbour gate)
  if (!(VOX.props.bastion || {}).line || !(MAP.walls || []).length) return p;
  const half = wallSection().half;
  for (const R of wallRings()) for (let i = 0; i < R.n; i++) {
    const a = R.pt[i], b = R.pt[(i + 1) % R.n];
    for (const [ax, c, w, r, d] of [[0, 'c', 'w', 'r', 'd'], [1, 'r', 'd', 'c', 'w']]) {
      if (Math.abs(a[ax] - b[ax]) > 1e-6) continue;               // a side running along the other axis
      const x = a[ax], lo = Math.min(a[1 - ax], b[1 - ax]), hi = Math.max(a[1 - ax], b[1 - ax]);
      if (p[r] + p[d] <= lo || p[r] >= hi) continue;
      if (Math.abs(p[c] - x) < 0.05) return Object.assign({}, p, { [c]: x - half, [w]: p[w] + half });
      if (Math.abs(p[c] + p[w] - x) < 0.05) return Object.assign({}, p, { [w]: p[w] + half });
    }
  }
  return p;
}
function wallLineGeometry() {
  const polys = MAP.walls || [], runsAll = MAP.wall_runs, S = wallSection(), P = S.P, { nc, s, cols } = S;
  if (!polys.length) return null;
  const y0 = -B, rings = wallRings(), onLine = new Map(), keep = [];
  for (const p of MAP.placements || []) {
    const sh = ruleFor(p.sprite).shape; if (!WALL_KEEP.has(sh)) continue;
    const bl = sh === 'bastion' && bastionOnLine(p);
    if (bl) onLine.set(bl.ring + ':' + bl.vertex, bl); else keep.push(sh === 'gate' ? gateSpan(p) : p);
  }
  const pos = [], nor = [], col = [], grn = [], c3 = new THREE.Color(), gStone = grainOf(P.stone);
  const put = (vs, n, hex, tone, g) => {                           // a flat polygon, its winding turned to face n
    const e1 = [vs[1][0] - vs[0][0], vs[1][1] - vs[0][1], vs[1][2] - vs[0][2]], e2 = [vs[2][0] - vs[0][0], vs[2][1] - vs[0][1], vs[2][2] - vs[0][2]];
    const fl = (e1[1] * e2[2] - e1[2] * e2[1]) * n[0] + (e1[2] * e2[0] - e1[0] * e2[2]) * n[1] + (e1[0] * e2[1] - e1[1] * e2[0]) * n[2] < 0, q = fl ? vs.slice().reverse() : vs;
    c3.set(hex); if (tone) c3.offsetHSL(0, 0, tone);
    for (let k = 1; k < q.length - 1; k++) for (const v of [q[0], q[k], q[k + 1]]) { pos.push(v[0], v[1], v[2]); nor.push(n[0], n[1], n[2]); col.push(c3.r, c3.g, c3.b); grn.push(g); }
  };
  const quad = (a, b, c, d, n, hex, tone, g) => put([a, b, c, d], n, hex, tone, g);
  const prism = (pl, ya, yb, topHex, tone, sides, gTop) => {      // a slab on a polygon: its sides (where asked) and its top
    const n = pl.length, cw = pl.reduce((acc, a, i) => { const b = pl[(i + 1) % n]; return acc + a[0] * b[1] - b[0] * a[1]; }, 0) < 0 ? -1 : 1;
    for (let i = 0; i < n; i++) if (!sides || sides[i]) {
      const a = pl[i], b = pl[(i + 1) % n], L = Math.hypot(b[0] - a[0], b[1] - a[1]) || 1;
      quad([a[0], ya, a[1]], [b[0], ya, b[1]], [b[0], yb, b[1]], [a[0], yb, a[1]], [(b[1] - a[1]) / L * cw, 0, -(b[0] - a[0]) / L * cw], P.stone, tone, gStone);
    }
    put(pl.map(q => [q[0], yb, q[1]]), [0, 1, 0], topHex, tone, gTop);
  };
  for (const bl of onLine.values()) {                              // the bastions on the line's corners: courses set back on the faces, a parapet on all but the gorge
    let top = null; const up = bl.frac == null ? nc : Math.max(1, Math.round(nc * bl.frac));   // under works: only its lower courses, no parapet
    for (let k = 0; k < up; k++) {
      top = offsetPoly(bl.base, bl.lean.map(l => l * k * s));
      prism(top, k ? k * B : y0, (k + 1) * B, k === nc - 1 ? P.floor : P.stone, k % 2 ? -0.03 : 0, null, 0);   // tops plain: on a step a block of grain broke up into slivers
    }
    if (up < nc) continue;
    const inner = offsetPoly(top, [B, B, B, B, 0]), y1 = nc * B, y2 = (nc + 1) * B, pin = cols[1][0], [[G1, n1, a1], [G2, n2, a2]] = bl.fl;
    const foot = (G, nn, aa) => { const q = [G[0] + nn[0] * pin, G[1] + nn[1] * pin]; return [q, [q[0] - aa[0] * B, q[1] - aa[1] * B]]; };
    const [f1, f1i] = foot(G1, n1, a1), [f2, f2i] = foot(G2, n2, a2), Y = (q, y) => [q[0], y, q[1]];
    // the parapet: on the faces, and on each flank from the curtain's own parapet outward, so the walk runs on onto the bastion (studio QA, 2026-12-21)
    [[f1, top[1], inner[1], f1i, n1], [top[1], top[2], inner[2], inner[1]], [top[2], top[3], inner[3], inner[2]], [top[3], f2, f2i, inner[3], n2]].forEach(([a, b, c, d, nEnd], i) => {
      let no = [b[1] - a[1], -(b[0] - a[0])]; const nl = Math.hypot(no[0], no[1]) || 1; no = [no[0] / nl, no[1] / nl];
      if (no[0] * (d[0] - a[0]) + no[1] * (d[1] - a[1]) > 0) no = [-no[0], -no[1]];
      put([Y(a, y2), Y(b, y2), Y(c, y2), Y(d, y2)], [0, 1, 0], P.stone, 0.02, 0);
      quad(Y(a, y1), Y(b, y1), Y(b, y2), Y(a, y2), [no[0], 0, no[1]], P.stone, 0.02, gStone);
      quad(Y(d, y1), Y(c, y1), Y(c, y2), Y(d, y2), [-no[0], 0, -no[1]], P.stone, 0.02, gStone);
      if (nEnd) { const [e, f] = i ? [b, c] : [a, d]; quad(Y(e, y1), Y(f, y1), Y(f, y2), Y(e, y2), [-nEnd[0], 0, -nEnd[1]], P.stone, 0.02, gStone); }   // its end, toward the walk
    });
  }
  polys.forEach((poly, pi) => {
    const runs = runsAll && runsAll[pi], R = rings[pi], n = R.n; if ((runs && !runs.length) || n < 2) return;
    const { pt, norm, cum, mit } = R, total = cum[n] || 1, gh = S.W.gate_half || 2.5, gr = S.W.gate_reach || 2.5;
    for (let i = 0; i < n; i++) {
      const j = (i + 1) % n, a = pt[i], b = pt[j], len = cum[i + 1] - cum[i], dx = (b[0] - a[0]) / len, dz = (b[1] - a[1]) / len;
      let spans = [[0, 1]];                                         // the side's stretches left standing: cut out each keep's footprint, then all but the built runs
      const cut = (lo, hi) => { spans = spans.flatMap(([u0, u1]) => (hi <= u0 || lo >= u1) ? [[u0, u1]] : [[u0, Math.max(u0, lo)], [Math.min(u1, hi), u1]].filter(([x, y]) => y - x > 1e-4)); };
      const flush = [];                                             // ends that meet a bastion's flank: no section shows there
      const bi = onLine.get(pi + ':' + i), bj = onLine.get(pi + ':' + j);
      if (bi) { cut(0, bi.g / len); flush.push(bi.g / len); }
      if (bj) { cut(1 - bj.g / len, 1); flush.push(1 - bj.g / len); }
      for (const gt of MAP.gates || []) {                            // a gate with no gatehouse (the 1586 start's are empty ground): the way through, as the 2D view leaves it
        if (keep.some(k => gt[0] + 0.5 > k.c && gt[0] + 0.5 < k.c + k.w && gt[1] + 0.5 > k.r && gt[1] + 0.5 < k.r + k.d)) continue;   // a gatehouse stands there: the wall stops at its sides
        const gx = gt[0] + 0.5 - a[0], gz = gt[1] + 0.5 - a[1], along = gx * dx + gz * dz;
        if (Math.abs(gx * dz - gz * dx) < gr && along > -gh && along < len + gh) cut((along - gh) / len, (along + gh) / len);
      }
      for (const k of keep) {                                       // where the line runs inside the footprint (the centre line, against the rectangle)
        let lo = 0, hi = 1;
        for (const [o, d, mn, mx] of [[a[0], b[0] - a[0], k.c, k.c + k.w], [a[1], b[1] - a[1], k.r, k.r + k.d]]) {
          if (Math.abs(d) < 1e-9) { if (o <= mn || o >= mx) { lo = 1; hi = 0; } continue; }
          const t0 = (mn - o) / d, t1 = (mx - o) / d; lo = Math.max(lo, Math.min(t0, t1)); hi = Math.min(hi, Math.max(t0, t1));
        }
        if (hi > lo) cut(lo, hi);
      }
      if (runs) spans = spans.flatMap(([u0, u1]) => runs.map(([r0, r1]) => [Math.max(u0, (r0 * total - cum[i]) / len), Math.min(u1, (r1 * total - cum[i]) / len)]).filter(([x, y]) => y - x > 1e-4));
      const ki = mit[i][0] * dx + mit[i][1] * dz, kj = mit[j][0] * dx + mit[j][1] * dz;   // the mitres' lean along the side: only at the corners; a cut partway along stands square to it
      const at = (u, t, y) => { const k = (u < 1e-6 ? ki : u > 1 - 1e-6 ? kj : 0) * t; return [a[0] + (b[0] - a[0]) * u + norm[i][0] * t + dx * k, y, a[1] + (b[1] - a[1]) * u + norm[i][1] * t + dz * k]; };
      const nO = [norm[i][0], 0, norm[i][1]], nI = [-norm[i][0], 0, -norm[i][1]], up = [0, 1, 0];
      for (const [u0, u1] of spans) {
        cols.forEach(([t0, t1, h, cap, tone], ci) => {
          const hin = ci ? cols[ci - 1][2] : y0, hout = ci < cols.length - 1 ? cols[ci + 1][2] : y0, st = P.stone;
          quad(at(u0, t0, h), at(u0, t1, h), at(u1, t1, h), at(u1, t0, h), up, cap, tone, 0);   // its top: the walk, a parapet's cap, a step (plain: a narrow top's grain broke into slivers)
          if (h > hout) quad(at(u0, t1, hout), at(u0, t1, h), at(u1, t1, h), at(u1, t1, hout), nO, st, tone, gStone);   // the face it shows outward
          if (h > hin) quad(at(u1, t0, hin), at(u1, t0, h), at(u0, t0, h), at(u0, t0, hin), nI, st, tone, gStone);      // and inward
          for (const [u, sg] of [[u0, -1], [u1, 1]]) if (u > 1e-4 && u < 1 - 1e-4 && !flush.some(x => Math.abs(x - u) < 1e-6))   // an end the wall was cut at: the section shows
            quad(at(u, t0, y0), at(u, t1, y0), at(u, t1, h), at(u, t0, h), [dx * sg, 0, dz * sg], st, tone, gStone);
        });
      }
    }
  });
  if (!pos.length) return null;
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
  g.setAttribute('color', new THREE.Float32BufferAttribute(col, 3)); g.setAttribute('grain', new THREE.BufferAttribute(new Uint8Array(grn), 1, true));
  return g;
}
function buildWallLine() {                                         // the wall's mesh, again at every redraw of the map (the 1586 layer's wall grows)
  const g = wallLineGeometry();
  if (wallMesh) { scene.remove(wallMesh); wallMesh.geometry.dispose(); wallMesh = null; }
  if (!g) return;
  wallMesh = new THREE.Mesh(g, cityMesh.material[0]); wallMesh.castShadow = true; wallMesh.receiveShadow = true; wallMesh.name = 'wallLine';
  scene.add(wallMesh);
}
function crossAt(L, u, v, y, col, alongU) { L.put(u - B * 0.2, v - B * 0.2, u + B * 0.2, v + B * 0.2, y, y + 3 * B, col); if (alongU) L.put(u - B * 0.8, v - B * 0.2, u + B * 0.8, v + B * 0.2, y + 2 * B, y + 2.4 * B, col); else L.put(u - B * 0.2, v - B * 0.8, u + B * 0.2, v + B * 0.8, y + 2 * B, y + 2.4 * B, col); }   // a Latin cross, the bar high (alongU: its arms run along u, for a gable that stands in a long side): seen from above the foot shortens, and a bar at the middle read as a cross upside down (Daniel, 2026-12-21, on the town hall)
function buildChurchCore(p, H, rule) {                                  // a nave under tile with buttresses; at the front a great door, and a bell tower, two, or a bell gable
  const P = Object.assign({}, VOX.props.church, rule.walls ? { wall: VOX.props.church[rule.walls] } : {}), L = lay(p, 0.1), n = rule.towers == null ? 1 : rule.towers, a = B, jit = ((hash(p.sprite) % 5) - 2) * 0.012;
  const tw = snapB(Math.min(Math.max(L.W * 0.3, 3 * B), 10 * B)), Hn = snapB(H * (P.nave || 0.6)), q = L.w(0, a, L.L - B, L.W - a);
  const Hb = roofed(q[0], q[1], q[2], q[3], Hn, 'tile', P.wall, jit, false, { along: L.alongX });
  for (let u = 2 * B; u < L.L - tw - 2 * B; u += 4 * B) {            // buttresses, and a high window between each pair
    L.put(u, 0, u + B, a, 0, snapB(Hb * 0.8), P.stone); L.put(u, L.W - a, u + B, L.W, 0, snapB(Hb * 0.8), P.stone);
    L.put(u + 1.75 * B, L.W - a, u + 2.75 * B, L.W - a + 0.02, Hb * 0.55, Hb * 0.55 + 1.5 * B, P.dark);
  }
  // the front: a wall higher than the roof, stepped to a point; the door in a stone frame; a round window
  const f0 = n >= 2 ? tw : a, f1 = n >= 1 ? L.W - tw : L.W - a, fm = (f0 + f1) / 2, fw = (f1 - f0) / 2, top = Hn + B, sh = B * (rule.gable ? 2 : 1);
  L.put(L.L - B, f0, L.L, f1, 0, top, P.wall, jit + 0.02);
  const steps = rule.gable ? 3 : 2; for (let i = 1; i <= steps; i++) L.put(L.L - B, fm - fw * (1 - i / (steps + 1)), L.L, fm + fw * (1 - i / (steps + 1)), top + (i - 1) * sh, top + i * sh, P.wall, jit + 0.02);
  const dw = Math.min(2 * B, fw - B), dh = Math.min(6 * B, snapB(Hb * 0.6));
  L.put(L.L, fm - dw - B * 0.5, L.L + B * 0.25, fm + dw + B * 0.5, 0, dh + B, P.stone); L.put(L.L + B * 0.25, fm - dw, L.L + B * 0.25 + 0.02, fm + dw, 0, dh, P.door);
  L.put(L.L, fm - B * 0.75, L.L + 0.02, fm + B * 0.75, dh + 2 * B, dh + 3.5 * B, P.dark);
  if (rule.gable) {                                                 // the espadaña: bells in openings in the wall itself
    for (const d of [-1, 1]) L.put(L.L, fm + d * B * 1.25 - B * 0.5, L.L + 0.02, fm + d * B * 1.25 + B * 0.5, top + B, top + 2.5 * B, P.dark);
    L.put(L.L, fm - B * 0.5, L.L + 0.02, fm + B * 0.5, top + 3 * B, top + 4.5 * B, P.dark);
  }
  crossAt(L, L.L - B * 0.5, fm, top + steps * sh, P.cross);
  for (let k = 0; k < n; k++) {                                     // the towers: a shaft, a belfry open on every face, a cornice, a pointed cap, a cross
    const v0 = k === 0 ? L.W - tw : 0, v1 = v0 + tw, u0 = L.L - tw, u1 = L.L, stump = rule.stump && k === 0;
    const Ht = stump ? snapB(Hn * 0.8) : Math.max(snapB(H), Hn + 5 * B), bel = Ht - 3 * B;
    L.put(u0, v0, u1, v1, 0, Ht, P.wall, jit - 0.02); L.put(u0 - B * 0.25, v0 - B * 0.25, u1 + B * 0.25, v1 + B * 0.25, snapB(Hb), snapB(Hb) + B * 0.5, P.stone);
    if (stump) { L.put(u0, v0, u0 + tw / 2, v1, Ht, Ht + B, P.wall, jit - 0.05); L.put(u0, v0, u0 + tw / 3, v0 + tw / 2, Ht + B, Ht + 2 * B, P.wall, jit - 0.07); continue; }
    const o = Math.min(B, tw / 2 - B * 0.5), c = (v0 + v1) / 2, d = (u0 + u1) / 2;
    L.put(u1, c - o, u1 + 0.02, c + o, bel, bel + 2 * B, P.dark); L.put(u0 - 0.02, c - o, u0, c + o, bel, bel + 2 * B, P.dark);
    L.put(d - o, v1, d + o, v1 + 0.02, bel, bel + 2 * B, P.dark); L.put(d - o, v0 - 0.02, d + o, v0, bel, bel + 2 * B, P.dark);
    L.put(u0 - B * 0.5, v0 - B * 0.5, u1 + B * 0.5, v1 + B * 0.5, Ht, Ht + B * 0.5, P.stone);
    let y = Ht + B * 0.5; for (let w = tw / 2 - B * 0.25; w > B * 0.4; w -= B * 0.75, y += B) L.put(d - w, c - w, d + w, c + w, y, y + B, P.cap, -0.02 * (Math.round(y / B) % 2));
    crossAt(L, d, c, y, P.cross);
    if (rule.scaffold) { const s = L.w(u0 - 1.5 * B, v0, u0 - B * 0.25, v1); scaffold(s[0], s[1], s[2], s[3], Ht - B, VOX.props.scaffold); }
  }
  if (rule.dome) {                                                  // a dome over the crossing: a drum, rings, a lantern
    const u = L.L * 0.3, c = L.W / 2, r = Math.max(2 * B, (L.W - 2 * a) * 0.28); let y = Hn + B;
    L.put(u - r, c - r, u + r, c + r, Hb, y, P.wall, jit);
    for (let w = r; w > B * 0.6; w -= B, y += B) L.put(u - w, c - w, u + w, c + w, y, y + B, P.dome, -0.02 * (Math.round(y / B) % 2));
    L.put(u - B * 0.4, c - B * 0.4, u + B * 0.4, c + B * 0.4, y, y + 1.5 * B, P.wall);
  }
}
/* The cathedral and the houses of government, second cut (Daniel, 2026-12-16: the cathedral should be closer to its 2D
   picture; the government buildings looked sloppy). Each is now read off its sprite in static/buildings/: the cathedral
   is ochre plaster between grey stone piers, with a pale carved portal and a tower standing beside the front; a house
   of government has a hollow arcade on pillars, a wooden gallery or an upper arcade, a hip roof, and its own mark. */
function roofOn(L, u0, v0, u1, v1, y, o = {}) {                     // a tile roof with its ridge along u. hip: the ends slope too. wall: the gable ends are filled in that colour
  const e = B * 0.5, half = (v1 - v0) / 2 + e, steps = Math.max(2, Math.round(half * (o.pitch || 0.65) / B)), cut = half / (steps + 0.3), col = o.col || VOX.roofs.tile;
  for (let i = 0; i < steps; i++) {
    const k = i * cut, h = o.hip ? k : 0, x = o.hip ? e : 0, tone = (o.jit || 0) - (i % 2 ? 0.045 : 0) - i * 0.006;
    L.put(u0 - x + h, v0 - e + k, u1 + x - h, v1 + e - k, y + i * B, y + (i + 1) * B, col, tone);
    const a = v0 - e + k + cut * 0.9, b = v1 + e - k - cut * 0.9;
    if (o.wall && !o.hip && b > a) { L.put(u1, a, u1 + 0.02, b, y + i * B, y + (i + 1) * B, o.wall, o.jit); L.put(u0 - 0.02, a, u0, b, y + i * B, y + (i + 1) * B, o.wall, o.jit); }
  }
  return y + steps * B;
}
function portalAt(L, u, c, w, h, P) {                               // the carved front: three tiers of pale stone, each narrower, columns, pinnacles, a door and two niches
  const s = w / 10, t1 = h * 0.45, t2 = h * 0.76, g = B * 0.4;
  L.put(u, c - 5 * s, u + B * 0.75, c + 5 * s, 0, t1, P.portal); L.put(u, c - 5.4 * s, u + B, c + 5.4 * s, t1, t1 + g, P.portal, -0.05);
  L.put(u, c - 4 * s, u + B * 0.5, c + 4 * s, t1 + g, t2, P.portal, 0.02); L.put(u, c - 4.4 * s, u + B * 0.75, c + 4.4 * s, t2, t2 + g, P.portal, -0.05);
  L.put(u, c - 2.4 * s, u + B * 0.5, c + 2.4 * s, t2 + g, h, P.portal, 0.03); L.put(u, c - 1.2 * s, u + B * 0.5, c + 1.2 * s, h, h + B * 0.75, P.portal, 0.03);
  for (const d of [-1, 1]) {
    L.put(u + B * 0.75, c + d * 3.6 * s - B * 0.3, u + B * 1.05, c + d * 3.6 * s + B * 0.3, 0, t1, P.portal, 0.05);
    L.put(u, c + d * 4.7 * s - B * 0.25, u + B * 0.5, c + d * 4.7 * s + B * 0.25, t1 + g, t1 + g + B * 1.75, P.portal, 0.04);
    L.put(u, c + d * 3.6 * s - B * 0.25, u + B * 0.5, c + d * 3.6 * s + B * 0.25, t2 + g, t2 + g + B * 1.5, P.portal, 0.04);
  }
  L.put(u + B * 0.75, c - 2 * s, u + B * 0.77, c + 2 * s, 0, h * 0.3, P.door); L.put(u + B * 0.75, c - 1.4 * s, u + B * 0.77, c + 1.4 * s, h * 0.3, h * 0.36, P.door);
  L.put(u + B * 0.5, c - 1.1 * s, u + B * 0.52, c + 1.1 * s, h * 0.52, h * 0.7, P.dark); L.put(u + B * 0.5, c - 0.7 * s, u + B * 0.52, c + 0.7 * s, h * 0.82, h * 0.94, P.dark);
}
function belfryAt(L, u0, v0, u1, v1, y, h, col, P) {                // a stage open on each face, a bell in the two the camera sees
  L.put(u0, v0, u1, v1, y, y + h, col);
  const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2, o = Math.max(B * 0.5, (u1 - u0) * 0.22), a = y + h * 0.2, b = y + h * 0.82;
  L.put(u1, cv - o, u1 + 0.02, cv + o, a, b, P.dark); L.put(u0 - 0.02, cv - o, u0, cv + o, a, b, P.dark); L.put(cu - o, v1, cu + o, v1 + 0.02, a, b, P.dark); L.put(cu - o, v0 - 0.02, cu + o, v0, a, b, P.dark);
  L.put(u1 + 0.02, cv - o * 0.5, u1 + 0.04, cv + o * 0.5, a + (b - a) * 0.3, b - B * 0.25, P.bell); L.put(cu - o * 0.5, v1 + 0.02, cu + o * 0.5, v1 + 0.04, a + (b - a) * 0.3, b - B * 0.25, P.bell);
}
function unfinishedTop(L, u0, v0, u1, v1, sh, col, P, inner) {             // plan B2 (landmarks concept, 2026-12-21): the tower of 1600, still going up: a bell stage with two arches a side, open to the sky, its top course ragged, a light scaffold round it
  const cu = (u0 + u1) / 2, cv = (v0 + v1) / 2, t = B * 0.5, hb = Math.max(4 * B, snapB((u1 - u0) * 0.9)), y = sh, S = VOX.props.scaffold;   // inner: the side ('v0' or 'v1') that stands against the nave
  L.put(u0, v0, u1, v0 + t, y, y + hb, col); L.put(u0, v1 - t, u1, v1, y, y + hb, col); L.put(u0, v0, u0 + t, v1, y, y + hb, col); L.put(u1 - t, v0, u1, v1, y, y + hb, col);
  L.put(u0 + t, v0 + t, u1 - t, v1 - t, y, y + 0.03, P.dark);       // the floor of the bell stage, seen from above, in shadow
  const ow = Math.max(B, snapB((u1 - u0) * 0.22)), ns = Math.max(2, Math.round(ow / (B * 0.5))), a = y + B, b = Math.max(a + 1.5 * B, y + hb - ns * B * 0.5 - B), T = P.trim || col;
  const hws = Array.from({ length: ns }, (_, i) => ow * Math.sqrt(1 - ((i + 0.5) / ns) ** 2));   // the head: a half-block course a step, each as wide as a round arch is at that height
  const arch = (put, c, ring) => {                                  // one wide round-headed arch a face, as the concept's bell stage (Daniel, 2026-12-21: "tower arches"); on the faces the eye sees a stone band follows the opening (QA recheck R1: a stepped point in a square board read as a keyhole)
    if (ring) {
      put(c - ow - B * 0.5, c - ow, 0, 0.03, a - B * 0.25, b, T, -0.03); put(c + ow, c + ow + B * 0.5, 0, 0.03, a - B * 0.25, b, T, -0.03);
      hws.forEach((hw, i) => put(c - hw - B * 0.5, c + hw + B * 0.5, 0, 0.03, b + i * B * 0.5, b + (i + 2) * B * 0.5, T, -0.03));
    }
    put(c - ow, c + ow, 0.03, 0.05, a, b, P.dark); hws.forEach((hw, i) => put(c - hw, c + hw, 0.03, 0.05, b + i * B * 0.5, b + (i + 1) * B * 0.5, P.dark));
  };
  arch((s0, s1, d0, d1, y0, y1, c, j) => L.put(u1 + d0, s0, u1 + d1, s1, y0, y1, c, j), cv, true);
  arch((s0, s1, d0, d1, y0, y1, c, j) => L.put(s0, v1 + d0, s1, v1 + d1, y0, y1, c, j), cu, true);
  arch((s0, s1, d0, d1, y0, y1, c, j) => L.put(u0 - d1, s0, u0 - d0, s1, y0, y1, c, j), cv, false);
  arch((s0, s1, d0, d1, y0, y1, c, j) => L.put(s0, v0 - d1, s1, v0 - d0, y0, y1, c, j), cu, false);
  const top = y + hb;                                               // the top: level, as the concept's, the back and the far side one course lower where the work has not reached (QA 2026-12-21: a ragged top read as battlements or fire)
  L.put(u0, v1 - t, u1, v1, top, top + B, col, 0.02); L.put(u1 - t, v0, u1, v1, top, top + B, col, 0.02);
  const T2 = top + B, g = B * 0.6, pw = B * 0.3;                    // the scaffold: four poles at the corners, a ring of planks every four blocks, after the concept's poles and rings (Daniel, 2026-12-21: the heavy braced frame "looks weird, it was better before")
  const pv0 = inner === 'v0' ? null : v0 - g - pw, pv1 = inner === 'v1' ? null : v1 + g, w0 = inner === 'v0' ? v0 : v0 - g - pw, w1 = inner === 'v1' ? v1 : v1 + g + pw;   // on the side against the nave no pole and no plank: they stood in its roof
  for (const pu of [u0 - g - pw, u1 + g]) for (const pv of [pv0, pv1]) if (pv != null) L.put(pu, pv, pu + pw, pv + pw, 0, T2 + 2 * B, S.pole, 0.03);
  for (let yy = 4 * B; yy <= T2 + 1e-6; yy += 4 * B) {
    if (pv1 != null) L.put(u0 - g - pw, v1 + g, u1 + g + pw, v1 + g + pw, yy, yy + B * 0.25, S.plank); if (pv0 != null) L.put(u0 - g - pw, v0 - g - pw, u1 + g + pw, v0 - g, yy, yy + B * 0.25, S.plank);
    L.put(u1 + g, w0, u1 + g + pw, w1, yy, yy + B * 0.25, S.plank); L.put(u0 - g - pw, w0, u0 - g, w1, yy, yy + B * 0.25, S.plank);
  }
}
function framedFront(L, u1, v0, v1, He, P, wallC) {                 // plan B2 (landmarks concept): a grey-beige stone frame on the coral front, an arched door in steps, a small window over it, stone coping up the stepped gable, a cross on top
  const mid = (v0 + v1) / 2, Wn = v1 - v0, T = P.trim, fw = snapB(Math.max(3 * B, Wn * 0.21)), ph = He + 2 * B;
  L.put(u1, mid - fw, u1 + B * 0.25, mid + fw, 0, ph, T, -0.02);                                                          // the stone panel
  for (const d of [-1, 1]) L.put(u1, mid + d * fw - B * 0.5, u1 + B * 0.5, mid + d * fw + B * 0.5, 0, ph + B * 0.5, T, -0.05);   // pilasters at its edges
  L.put(u1, mid - fw - B * 0.5, u1 + B * 0.5, mid + fw + B * 0.5, ph, ph + B * 0.5, T, -0.05);                            // a cornice over it
  const dw = snapB(Math.max(1.5 * B, Wn * 0.11)), dh = snapB(He * 0.5);
  L.put(u1 + B * 0.25, mid - dw - B * 0.75, u1 + B * 0.6, mid + dw + B * 0.75, 0, dh + B, T, 0.04);                       // the door's surround, standing proud
  L.put(u1 + B * 0.25, mid - dw - B * 0.25, u1 + B * 0.6, mid + dw + B * 0.25, dh + B, dh + 1.75 * B, T, 0.04);            // its head, a step in
  L.put(u1 + B * 0.6, mid - dw, u1 + B * 0.62, mid + dw, 0, dh, P.door); L.put(u1 + B * 0.6, mid - dw + B * 0.5, u1 + B * 0.62, mid + dw - B * 0.5, dh, dh + B * 0.5, P.door);   // the door, its arch in a step
  L.put(u1 + B * 0.25, mid - B * 0.5, u1 + B * 0.27, mid + B * 0.5, dh + 2.75 * B, dh + 4.25 * B, P.dark);                  // the small window over it
  const e = B * 0.5, half = Wn / 2 + e, steps = Math.max(2, Math.round(half * 0.65 / B)), cut = half / (steps + 0.3);       // the same steps as roofOn's gable
  for (let i = 0; i < steps; i++) { const k = i * cut, y = He + i * B; L.put(u1 - B * 0.25, v0 - e + k, u1 + B * 0.25, v0 - e + k + cut, y, y + 1.25 * B, T, -0.03); L.put(u1 - B * 0.25, v1 + e - k - cut, u1 + B * 0.25, v1 + e - k, y, y + 1.25 * B, T, -0.03); }
  const apex = He + steps * B; L.put(u1 - B * 0.25, mid - cut * 0.6, u1 + B * 0.25, mid + cut * 0.6, apex - B * 0.25, apex + B * 0.25, T, -0.03); crossAt(L, u1, mid, apex + B * 0.25, T);
}
function sideDoorAt(L, u, v, He, P, hmax = Infinity) {             // a door in the nave's side, in its own stone frame; hmax: the top of its frame stays under that
  const T = P.trim, h = snapB(Math.min(He * 0.4, hmax - 1.5 * B));
  L.put(u - 1.25 * B, v, u + 1.25 * B, v + B * 0.3, 0, h + B, T, 0.03); L.put(u - 0.75 * B, v, u + 0.75 * B, v + B * 0.3, h + B, h + 1.5 * B, T, 0.03);
  L.put(u - 0.75 * B, v + B * 0.3, u + 0.75 * B, v + B * 0.32, 0, h, P.door); L.put(u - B * 0.4, v + B * 0.3, u + B * 0.4, v + B * 0.32, h, h + B * 0.4, P.door);
}
function cathedralTower(L, u0, v0, u1, v1, kind, He, P, o = {}) {           // dome: the finished tower. open: one stage of bells, no top. stub: a stump. merlon: a stump with merlons. balustrade: the great church's
  const col = kind === 'dome' ? P.tower : kind === 'cap' ? P[o.towerWalls || 'white'] : o.towerWalls ? P[o.towerWalls] : P.stone, m = B * 0.25, cu = (u0 + u1) / 2, cv = (v0 + v1) / 2, w = (u1 - u0) / 2;
  const band = y => L.put(u0 - m, v0 - m, u1 + m, v1 + m, y, y + B * 0.5, col, -0.05);
  const rim = y => { L.put(u0, v0, u1, v0 + B * 0.5, y, y + B * 0.75, col); L.put(u0, v1 - B * 0.5, u1, v1, y, y + B * 0.75, col); L.put(u0, v0, u0 + B * 0.5, v1, y, y + B * 0.75, col); L.put(u1 - B * 0.5, v0, u1, v1, y, y + B * 0.75, col); L.put(u0 + B * 0.5, v0 + B * 0.5, u1 - B * 0.5, v1 - B * 0.5, y, y + 0.03, P.dark); };
  const sh = snapB(He * ({ stub: 0.85, merlon: 0.8, dome: 1.25, balustrade: 1.5, cap: 1.1 }[kind] || 1.0) * (o.tall || 1));
  L.put(u0, v0, u1, v1, 0, sh, col); L.put(u0 - 0.03, v0 - 0.03, u1 + 0.03, v1 + 0.03, 0, 1.5 * B, col, -0.06);
  for (const f of sh > 10 * B ? [0.4, 0.72] : [0.55]) L.put(u1, cv - B * 0.3, u1 + 0.02, cv + B * 0.3, sh * f, sh * f + 1.5 * B, P.dark);
  if (kind === 'stub') return rim(sh);
  if (kind === 'unfinished') return unfinishedTop(L, u0, v0, u1, v1, sh, col, P, o.inner);
  band(sh); let y = sh + B * 0.5;
  if (kind === 'merlon') { const q = L.w(u0, v0, u1, v1); crenels(q[0], q[1], q[2], q[3], y, B, col); if (o.cross) { L.put(cu - B * 0.25, cv - B * 0.25, cu + B * 0.25, cv + B * 0.25, y, y + 4 * B, P.door); L.put(cu - B * 0.25, cv - 1.25 * B, cu + B * 0.25, cv + 1.25 * B, y + 2.25 * B, y + 2.75 * B, P.door); } return; }
  const hb = Math.max(4 * B, snapB(He * 0.4));
  belfryAt(L, u0 + m, v0 + m, u1 - m, v1 - m, y, hb, col, P); y += hb; band(y); y += B * 0.5;
  if (kind === 'open') return rim(y);
  if (kind === 'cap') {                                            // a parish tower: four slopes of tile to a point, a cross
    for (let q = w + B * 0.25; q > B * 0.3; q -= B * 0.6, y += B * 0.75) L.put(cu - q, cv - q, cu + q, cv + q, y, y + B * 0.75, VOX.roofs.tile, -0.02 * (Math.round(q / B * 2) % 2));
    return crossAt(L, cu, cv, y, P.door);
  }
  const ph = kind === 'dome' ? 1.5 * B : B * 0.75;                  // pinnacles at the corners, or a balustrade's posts
  for (const a of [u0, u1 - B * 0.5]) for (const b of [v0, v1 - B * 0.5]) L.put(a, b, a + B * 0.5, b + B * 0.5, y, y + ph, col, 0.03);
  if (kind === 'balustrade') { L.put(u0, v0, u1, v0 + B * 0.25, y + B * 0.5, y + B * 0.75, col); L.put(u0, v1 - B * 0.25, u1, v1, y + B * 0.5, y + B * 0.75, col); L.put(u0, v0, u0 + B * 0.25, v1, y + B * 0.5, y + B * 0.75, col); L.put(u1 - B * 0.25, v0, u1, v1, y + B * 0.5, y + B * 0.75, col); }
  const r = Math.max(B, w - B), dh = kind === 'dome' ? 2 * B : B;
  L.put(cu - r, cv - r, cu + r, cv + r, y, y + dh, col, 0.02);
  if (kind === 'dome') { L.put(cu + r, cv - B * 0.3, cu + r + 0.02, cv + B * 0.3, y + B * 0.4, y + B * 1.6, P.dark); L.put(cu - B * 0.3, cv + r, cu + B * 0.3, cv + r + 0.02, y + B * 0.4, y + B * 1.6, P.dark); }
  y += dh; L.put(cu - r - m, cv - r - m, cu + r + m, cv + r + m, y, y + B * 0.25, col, -0.05); y += B * 0.25;
  for (let q = r; q > B * 0.35; q -= B * 0.5, y += B * 0.6) L.put(cu - q, cv - q, cu + q, cv + q, y, y + B * 0.6, P.dome, -0.015 * (Math.round(q / B * 2) % 2));
  L.put(cu - B * 0.15, cv - B * 0.15, cu + B * 0.15, cv + B * 0.15, y, y + 1.25 * B, col); L.put(cu - B * 0.3, cv - B * 0.3, cu + B * 0.3, cv + B * 0.3, y + 1.25 * B, y + 1.75 * B, col);
}
function raftersOn(L, u0, v0, u1, v1, y, P, wall) {                 // a roof still in frame: pairs of rafters, a ridge beam, a purlin a side, the gable ends in stone
  const half = (v1 - v0) / 2, steps = Math.max(2, Math.round(half * 0.65 / B)), c = half / steps, t = B * 0.35, n = Math.max(2, Math.round((u1 - u0) / (2.5 * B)));
  for (let k = 0; k <= n; k++) { const u = u0 + (u1 - u0 - t) * k / n; for (let i = 0; i < steps; i++) { L.put(u, v0 + i * c, u + t, v0 + (i + 1) * c + 0.02, y + i * B, y + (i + 1) * B, P.wood); L.put(u, v1 - (i + 1) * c - 0.02, u + t, v1 - i * c, y + i * B, y + (i + 1) * B, P.wood); } }
  const mid = (v0 + v1) / 2, hy = y + Math.floor(steps / 2) * B;
  L.put(u0, mid - t / 2, u1, mid + t / 2, y + steps * B - t, y + steps * B, P.wood, -0.05);
  L.put(u0, v0 + half * 0.5 - t / 2, u1, v0 + half * 0.5 + t / 2, hy, hy + t, P.wood, -0.05); L.put(u0, v1 - half * 0.5 - t / 2, u1, v1 - half * 0.5 + t / 2, hy, hy + t, P.wood, -0.05);
  if (wall) for (let i = 0; i < steps; i++) { const a = v0 + i * c + c * 0.5, b = v1 - i * c - c * 0.5; if (b > a) { L.put(u1 - B, a, u1, b, y + i * B, y + (i + 1) * B, wall); L.put(u0, a, u0 + B, b, y + i * B, y + (i + 1) * B, wall); } }
}
function basilicaOn(L, u1, v0, v1, He, P) {                         // the great church in stone: a high nave between two lower aisles, a rose window, three doors, steps
  const Wn = v1 - v0, aw = snapB(Wn * 0.27), n0 = v0 + aw, n1 = v1 - aw, Ha = snapB(He * 0.62), Hn = snapB(He * 1.15), st = P.stone, mid = (v0 + v1) / 2, e = B * 0.5;
  L.put(0, v0, u1, v1, 0, Ha, st); L.put(0, n0, u1, n1, 0, Hn, st, 0.02); L.put(-0.03, v0 - 0.03, u1 + 0.03, v1 + 0.03, 0, B, st, -0.06);
  const rs = Math.max(2, Math.round(aw * 0.5 / B)), c = (aw + e) / (rs + 0.3);
  for (let i = 0; i < rs; i++) {                                    // the aisles' roofs lean on the nave
    const tone = -(i % 2 ? 0.045 : 0) - i * 0.006;
    L.put(0, n1, u1, v1 + e - i * c, Ha + i * B, Ha + (i + 1) * B, VOX.roofs.tile, tone); L.put(0, v0 - e + i * c, u1, n0, Ha + i * B, Ha + (i + 1) * B, VOX.roofs.tile, tone);
    L.put(u1, n1, u1 + 0.02, Math.max(n1, v1 + e - i * c - c * 0.8), Ha + i * B, Ha + (i + 1) * B, st); L.put(u1, Math.min(n0, v0 - e + i * c + c * 0.8), u1 + 0.02, n0, Ha + i * B, Ha + (i + 1) * B, st);
  }
  roofOn(L, 0, n0, u1, n1, Hn, { wall: st });
  const nb = Math.max(3, Math.round(u1 / (5 * B)));
  for (let k = 0; k <= nb; k++) {                                   // buttresses down the aisle, a window in each bay of aisle and nave
    const u = (u1 - B) * k / nb, uc = u + (u1 - B) / nb / 2 + B * 0.5;
    L.put(u, v1, u + B, v1 + B * 0.5, 0, Ha - B, st, -0.03); L.put(u, v0 - B * 0.5, u + B, v0, 0, Ha - B, st, -0.03);
    if (k < nb) { L.put(uc - B * 0.4, v1, uc + B * 0.4, v1 + 0.02, Ha * 0.45, Ha * 0.45 + 1.75 * B, P.dark); L.put(uc - B * 0.35, n1, uc + B * 0.35, n1 + 0.02, Ha + rs * B + B * 0.5, Math.min(Hn - B * 0.5, Ha + rs * B + 2 * B), P.dark); }
  }
  L.put(u1 * 0.35 - B * 0.9, v1, u1 * 0.35 + B * 0.9, v1 + 0.03, 0, 2.75 * B, P.door);                  // the side door
  for (const [v, h] of [[v0, Ha], [n0 - B * 0.5, Hn], [n1 - B * 0.5, Hn], [v1 - B, Ha]]) L.put(u1, v, u1 + B * 0.5, v + B, 0, h, st, -0.03);   // the front's pilasters
  const ry = Hn * 0.66;
  L.put(u1, mid - 1.75 * B, u1 + B * 0.3, mid + 1.75 * B, ry - 1.75 * B, ry + 1.75 * B, P.portal, -0.03); L.put(u1 + B * 0.3, mid - 1.25 * B, u1 + B * 0.32, mid + 1.25 * B, ry - 1.25 * B, ry + 1.25 * B, P.dark); L.put(u1 + B * 0.32, mid - B * 0.3, u1 + B * 0.34, mid + B * 0.3, ry - B * 0.3, ry + B * 0.3, P.portal);
  const door = (c, hw, h) => { L.put(u1, c - hw - B * 0.5, u1 + B * 0.5, c + hw + B * 0.5, 0, h + B, P.portal, -0.04); L.put(u1 + B * 0.5, c - hw, u1 + B * 0.52, c + hw, 0, h, P.door); L.put(u1 + B * 0.5, c - hw * 0.65, u1 + B * 0.52, c + hw * 0.65, h, h + B * 0.5, P.door); };
  door(mid, 1.25 * B, 4.25 * B); door((v0 + n0) / 2, B * 0.75, 3.25 * B); door((n1 + v1) / 2, B * 0.75, 3.25 * B);
  for (let i = 0; i < 3; i++) L.put(u1, v0 - B * 0.5, u1 + (3 - i) * B, v1 + B * 0.5, i * B * 0.4, (i + 1) * B * 0.4, P.paving, -0.025 * i);   // the steps
}
function cathedralWorks(L, u1, v0, v1, He, tw, P, key, tv = 0) {            // the cathedral going up: a platform, walls at every height, columns standing, a portal arch, a tower begun
  const y0 = B * 0.5, hi = snapB(He * 1.0), t = B, st = P.stone, mid = (v0 + v1) / 2, n = Math.max(4, Math.round(u1 / (2.5 * B)));
  L.put(0, 0, L.L, L.W, 0, y0, P.paving);
  for (let k = 0; k < n; k++) {
    const a = u1 * k / n, b = u1 * (k + 1) / n, f = (k + 0.5) / n;
    L.put(a, v0, b, v0 + t, y0, y0 + snapB(hi * (0.7 + 0.3 * f)), st, (k % 2) * 0.02);
    if (f < 0.35 || f > 0.6) L.put(a, v1 - t, b, v1, y0, y0 + snapB(hi * (f < 0.35 ? 0.85 - f : 0.5 + 0.9 * (f - 0.6))), st, (k % 2) * 0.02);   // a breach left for the carts
  }
  for (let k = 0; k < 4; k++) L.put(0, v0 + (v1 - v0) * k / 4, t, v0 + (v1 - v0) * (k + 1) / 4, y0, y0 + snapB(hi * (0.85 - 0.08 * k)), st, (k % 2) * 0.02);
  L.put(u1 - t, v0, u1, mid - 2 * B, y0, y0 + hi, st); L.put(u1 - t, mid + 2 * B, u1, v1, y0, y0 + snapB(hi * 0.7), st);
  L.put(u1 - t, mid - 2.5 * B, u1 + B * 0.25, mid - 2 * B, y0, y0 + hi * 0.8, P.portal); L.put(u1 - t, mid + 2 * B, u1 + B * 0.25, mid + 2.5 * B, y0, y0 + hi * 0.8, P.portal);
  L.put(u1 - t, mid - 2.5 * B, u1 + B * 0.25, mid + 2.5 * B, y0 + hi * 0.8, y0 + hi * 0.8 + B, P.portal, -0.03);
  for (const v of [v0 + (v1 - v0) * 0.33, v0 + (v1 - v0) * 0.67]) for (let u = 3 * B; u < u1 - 3 * B; u += 4 * B) {   // the nave's columns, some to their capitals
    const full = hash(key + u + ':' + v) % 3 > 0, h = full ? hi * 0.9 : hi * 0.35;
    L.put(u - B * 0.4, v - B * 0.4, u + B * 0.4, v + B * 0.4, y0, y0 + h, P.portal, 0.02); if (full) L.put(u - B * 0.6, v - B * 0.6, u + B * 0.6, v + B * 0.6, y0 + h, y0 + h + B * 0.4, P.portal, -0.03);
  }
  if (tw) cathedralTower(L, u1 - tw, tv, u1, tv + tw, 'merlon', He * 0.75, P);
  const s = L.w(u1 + B * 0.5, mid + 3 * B, Math.min(L.L, u1 + 3 * B), v1); scaffold(s[0], s[1], s[2], s[3], hi, VOX.props.scaffold);
  const q = L.w(u1 + B * 0.5, v0 + B, Math.min(L.L, u1 + 3 * B), v0 + 5 * B); stack(q[0], q[1], q[2], q[3], VOX.props.stack, false);
}
function burntCathedral() {                                          // the wounded cathedral of 1586 (Daniel, 2026-12-21: "big hole but almost intact in colour"): every colour of it taken toward soot as a ruin's plain wall is, the tiles part way, the broken edges charred
  const P = VOX.props.cathedral, G = P.burnt || {}, keep = new Set(['dark', 'inside', 'door']), out = {};
  for (const [k, v] of Object.entries(P)) out[k] = typeof v === 'string' && v[0] === '#' && !keep.has(k) ? sooted(v, G.walls ?? 0.65) : v;
  out.sooty = sooted(P.sooty, G.edge ?? 1); out.char = sooted(P.plaster, G.edge ?? 1); out.tile = sooted(VOX.roofs.tile, G.roof ?? 0.75);
  return out;
}
function buildCathedral(p, H, rule) {
  const broken = rule.roof === 'broken', P = broken ? burntCathedral() : VOX.props.cathedral, L = lay(p, 0.1), kind = rule.tower || 'none';
  const tw = kind === 'none' ? 0 : snapB(Math.min(Math.max(L.W * 0.26, 4 * B), 8 * B)), side = rule.scaffold ? 2.5 * B : B * 0.75;
  const u1 = L.L - (rule.basilica || rule.works ? 3.5 * B : 1.25 * B), near = !!tw && !rule.noflip && (L.alongX ? !rule.right : !!rule.right), tv = near ? L.W - tw : 0;   // the tower stands to the left of the front as the eye sees it
  const v0 = tw && !near ? tw + B * 0.5 : B * 0.75, v1 = near ? L.W - tw - B * 0.5 : L.W - side, Wn = v1 - v0, mid = (v0 + v1) / 2;
  const He = snapB(Math.min(Wn * 0.6, Math.max(H * 0.55, 8 * B)));
  if (rule.works) return cathedralWorks(L, u1, v0, v1, He, tw, P, p.sprite, tv);
  if (tw) { const t0 = rule.back ? 0 : u1 - tw; cathedralTower(L, t0, tv, t0 + tw, tv + tw, kind, He, P, Object.assign({}, rule, { inner: near ? 'v0' : 'v1' })); }
  if (rule.basilica) return basilicaOn(L, u1, v0, v1, He, P);
  const wallC = rule.bare ? P.stone : P[rule.walls || 'plaster'], e = B * 0.5, ca = broken ? snapB(u1 * 0.34) : u1, cb = broken ? snapB(u1 * 0.72) : u1;
  // The aisle (Daniel, 2026-12-21, after the landmarks concept): on the side the eye sees, a lower aisle under its own lean-to roof, the nave rising over it
  // with a window in each bay above the aisle's roof. The front's frame and gable are the nave's.
  const aw = rule.aisle && !broken ? snapB(Wn * 0.3) : 0, nv = v1 - aw, Ha = snapB(He * 0.5), rs = aw ? Math.max(2, Math.round(aw * 0.45 / B)) : 0, ac = (aw + e) / (rs + 0.3), at = Ha + rs * B;
  L.put(0, v0, ca, nv, 0, He, wallC); if (aw) L.put(0, nv, u1, v1, 0, Ha, wallC);
  L.put(-0.03, v0 - 0.03, u1 + 0.03, v1 + 0.03, 0, 1.5 * B, rule.bare ? P.stone : P[rule.base || 'base'], rule.bare ? -0.06 : 0);
  if (broken) {                                                     // the wound: a stretch of the wall the eye sees is down and the roof over it gone; the front and its roof stand
    L.put(cb, v0, u1, v1, 0, He, wallC); L.put(ca, v0, cb, v0 + B, 0, He, wallC); L.put(ca, v0 + B, cb, v1, 1.5 * B, 1.5 * B + 0.03, P.inside);
    L.put(ca, v0 + B, ca + 0.04, v1, 1.5 * B, He, P.sooty); L.put(cb - 0.04, v0 + B, cb, v1, 1.5 * B, He, P.sooty); L.put(ca, v0 + B, cb, v0 + B + 0.04, 1.5 * B, He, P.sooty, -0.04);
    const n = Math.max(3, Math.round((cb - ca) / (2 * B)));
    for (let k = 0; k < n; k++) {                                   // the far wall broken down in steps, each charred along its top
      const t = Math.abs((k + 0.5) / n - 0.5) * 2, hk = snapB(He * (0.2 + 0.75 * t * t)), ka = ca + (cb - ca) * k / n, kb = ca + (cb - ca) * (k + 1) / n;
      L.put(ka, v1 - B, kb, v1, 0, hk - B * 0.5, wallC, -0.02 * (k % 2)); L.put(ka, v1 - B, kb, v1, hk - B * 0.5, hk, P.char);
    }
    for (const f of [0.3, 0.7]) { const u = ca + (cb - ca) * f; L.put(u - B * 0.4, mid - B * 0.4, u + B * 0.4, mid + B * 0.4, 1.5 * B, He * 0.75, P.portal); }
    const s = L.w(ca + B, mid, cb - B, v1 - B); strew(s[0], s[1], s[2], s[3], 14, VOX.props.ruin.rubble, p.sprite);
    const o = L.w(ca, v1, cb, v1 + 2.5 * B); strew(o[0], o[1], o[2], o[3], 22, VOX.props.ruin.rubble, p.sprite + 'o');   // what fell lies outside
  }
  const np = Math.max(2, Math.round(u1 / (7 * B))), sd = rule.sidedoor ? snapB(u1 * 0.42) : -1e9;   // the side door, and no window over it
  for (let k = 0; k <= np; k++) {                                   // grey stone piers down both sides, a window between each pair
    const u = (u1 - 1.5 * B) * k / np, uc = u + (u1 - 1.5 * B) / np / 2 + B * 0.75;
    if (rule.piers !== false && !(broken && u > ca && u < cb - B)) { L.put(u, v1, u + 1.5 * B, v1 + e, 0, aw ? Ha : He, P.stone, -0.02); L.put(u, v0 - e, u + 1.5 * B, v0, 0, He, P.stone, -0.02); }
    if (k < np && !(broken && uc > ca - B && uc < cb + B)) { const ww = rule.lancets ? B * 0.4 : B * 0.6, wy = aw ? snapB(Ha * 0.3) : rule.lancets ? He * 0.42 : He * 0.5, wh = Math.min(rule.lancets ? 3.5 * B : 2 * B, aw ? Ha - wy - B : Infinity); if (aw && He - 0.75 * B - (at + 0.5 * B) >= 1.25 * B) L.put(uc - ww, nv, uc + ww, nv + 0.02, at + 0.5 * B, He - 0.75 * B, P.dark); if (uc < u1 - tw - B && !rule.back) L.put(uc - ww, v0 - 0.02, uc + ww, v0, wy, wy + wh, P.dark); if (Math.abs(uc - sd) > 2.5 * B) { L.put(uc - ww, v1, uc + ww, v1 + 0.02, wy, wy + wh, P.dark); L.put(uc - ww - B * 0.25, v1, uc + ww + B * 0.25, v1 + B * 0.15, wy - B * 0.3, wy, rule.lancets ? P.trim : P.stone); } }
  }
  if (rule.piers !== false) { L.put(u1, v0 - e, u1 + e, v0 + B, 0, He, P.stone, -0.02); L.put(u1, v1 - B, u1 + e, v1 + e, 0, aw ? Ha : He, P.stone, -0.02); }
  if (rule.roof === 'rafters') { L.put(B, v0 + B, u1 - B, v1 - B, He, He + 0.03, P.dark); raftersOn(L, 0, v0, u1, v1, He, P, wallC); }
  else if (broken) {
    roofOn(L, 0, v0, ca, v1, He, { wall: wallC, col: P.tile }); roofOn(L, cb, v0, u1, v1, He, { wall: wallC, col: P.tile });
    const half = Wn / 2 + e, steps = Math.max(2, Math.round(half * 0.65 / B)), c = half / (steps + 0.3);
    for (let i = 0; i < steps; i++) L.put(ca, v0 - e + i * c, cb, Math.min(mid, v0 - e + (i + 2.2) * c), He + i * B, He + (i + 1) * B, P.tile || VOX.roofs.tile, -(i % 2 ? 0.045 : 0));   // the far slope still up
  } else {
    roofOn(L, 0, v0, u1, nv, He, { wall: wallC });
    for (let i = 0; i < rs; i++) {                                  // the aisle's lean-to, leaning on the nave, its front end filled in the wall's colour
      const y = Ha + i * B, out = v1 + e - i * ac;
      L.put(0, nv, u1, out, y, y + B, VOX.roofs.tile, -(i % 2 ? 0.045 : 0) - i * 0.006); L.put(u1, nv, u1 + 0.02, Math.max(nv, out - ac * 0.8), y, y + B, wallC);
    }
  }
  if (rule.plain) {                                                 // a parish door: wide, plain, under a wooden lintel, a cross above it
    const dw = Math.min(1.75 * B, Wn * 0.2), dh = Math.min(He * 0.5, 4.5 * B);
    L.put(u1, mid - dw, u1 + 0.07, mid + dw, 0, dh, P.door); L.put(u1, mid - dw - B * 0.15, u1 + B * 0.15, mid + dw + B * 0.15, dh, dh + B * 0.3, P.wood);
    L.put(u1, mid - B * 0.2, u1 + B * 0.15, mid + B * 0.2, dh + B, Math.min(He - B * 0.25, dh + 3.5 * B), P.door); L.put(u1, mid - B * 0.9, u1 + B * 0.15, mid + B * 0.9, dh + 2.1 * B, dh + 2.5 * B, P.door);
  } else if (rule.rose) {                                           // a smaller portal under a round window
    portalAt(L, u1, mid, Wn * 0.34, He * 0.6, P);
    L.put(u1, mid - 1.25 * B, u1 + B * 0.2, mid + 1.25 * B, He * 0.72, He * 0.72 + 2.5 * B, P.stone, -0.03); L.put(u1 + B * 0.2, mid - B * 0.8, u1 + B * 0.22, mid + B * 0.8, He * 0.72 + B * 0.45, He * 0.72 + 2.05 * B, P.dark);
  } else if (rule.front === 'framed') {
    framedFront(L, u1, v0, nv, He, P, wallC); if (rule.sidedoor) sideDoorAt(L, sd, v1, He, P, aw ? Ha : Infinity);
    // no coping up the aisle's front: in steps beside the tower it read as broken battlements (2026-12-21); its tiles end it, as every lean-to's do
  }
  else portalAt(L, u1, mid, Wn * 0.42, He * 0.98, P);
  if (rule.scaffold) { const s = L.w(u1 * 0.3, v1 + B * 0.6, Math.min(u1 * 0.8, near ? u1 - tw - B : u1), v1 + B * 2.25); scaffold(s[0], s[1], s[2], s[3], He, VOX.props.scaffold); }
  if (rule.bare && !rule.plain) { L.put(u1, mid - Wn * 0.3, u1 + 0.03, mid + Wn * 0.3, 0, He, P.plaster); const q = L.w(u1 + B * 0.15, v1 - 3.5 * B, L.L, v1 - B * 0.5); stack(q[0], q[1], q[2], q[3], VOX.props.stack, false); }   // plaster still round the portal; cut stone waiting at the corner
  if (rule.espadana) {                                              // a wall of three bells over the front
    const hs = Math.max(2, Math.round((Wn / 2 + e) * 0.65 / B)) * B, w = Wn * 0.42, y = He + hs - B;
    L.put(u1 - B, v0, u1, v1, He, y, wallC, 0.02); L.put(u1 - B, mid - w, u1, mid + w, y, y + 3 * B, wallC, 0.02); L.put(u1 - B, mid - w * 0.5, u1, mid + w * 0.5, y + 3 * B, y + 5 * B, wallC, 0.02);
    for (const d of [-1, 1]) L.put(u1, mid + d * w * 0.5 - B * 0.4, u1 + 0.02, mid + d * w * 0.5 + B * 0.4, y + B * 0.6, y + 2.4 * B, P.dark);
    L.put(u1, mid - B * 0.4, u1 + 0.02, mid + B * 0.4, y + 3.4 * B, y + 4.6 * B, P.dark); crossAt(L, u1 - B * 0.5, mid, y + 5 * B, P.door);
  }
}
function civicWarehouse(L, P, H, jit, wall) {                        // plan B2 (landmarks concept, 2026-12-21): the customs house as a long stone warehouse: one tall floor, pilasters down its side with a small window between each pair, a gable roof, great double doors in the gable end, a round window over them, crates by the door
  const Hw = snapB(Math.max(6 * B, Math.min(H * 0.55, 9 * B))), W = L.W, n = Math.max(3, Math.round(L.L / (3.5 * B))), bw = L.L / n;
  L.put(0, 0, L.L, W, 0, Hw, wall, jit); L.put(-0.03, -0.03, L.L + 0.03, W + 0.03, 0, B * 0.5, P.stone_wall, -0.04);
  for (let k = 0; k <= n; k++) { const a = Math.min(L.L - B * 0.75, Math.max(0, k * bw - B * 0.375)); L.put(a, W, a + B * 0.75, W + B * 0.3, 0, Hw, wall, -0.05); }   // pilasters, a shade darker
  for (let k = 0; k < n; k++) { const c = (k + 0.5) * bw; L.put(c - B * 0.4, W, c + B * 0.4, W + 0.02, Hw * 0.5, Hw * 0.5 + 1.5 * B, P.dark); }
  L.put(L.L, W - B * 0.75, L.L + B * 0.3, W, 0, Hw, wall, -0.05); L.put(L.L, 0, L.L + B * 0.3, B * 0.75, 0, Hw, wall, -0.05);   // the end's corners
  const m = W / 2, dw = snapB(Math.max(1.5 * B, W * 0.22)), dh = snapB(Math.min(Hw - 1.5 * B, Hw * 0.7));
  L.put(L.L, m - dw - B * 0.25, L.L + B * 0.2, m + dw + B * 0.25, dh, dh + B * 0.5, P.stone_wall, -0.03);   // the lintel
  for (let v = m - dw, i = 0; v < m + dw - 1e-6; v += B * 0.5, i++) { L.put(L.L, v, L.L + 0.03, Math.min(m + dw, v + B * 0.5), 0, dh, P.plank || P.door, i % 2 ? -0.02 : 0.02); if (i) L.put(L.L + 0.03, v - 0.015, L.L + 0.035, v + 0.015, 0, dh, P.dark); }   // the doors in planks, a dark seam between each (QA 2026-12-21: planks a shade apart in a dark wood read as an iron grille)
  L.put(L.L + 0.03, m - 0.02, L.L + 0.04, m + 0.02, 0, dh, P.dark);
  const top = roofOn(L, 0, 0, L.L, W, Hw, { wall, jit });
  L.put(L.L, m - B * 0.5, L.L + 0.02, m + B * 0.5, Hw + B * 0.5, Hw + 1.5 * B, P.dark);   // a small window in the gable
  for (const [dv, du, s] of [[-dw - 1.25 * B, 0.15, 0.7], [-dw - 2.1 * B, 0.2, 0.55], [dw + 1.3 * B, 0.15, 0.6]]) { const c = m + dv, sz = s * B; L.put(L.L + du, c - sz, L.L + du + 2 * sz, c + sz, 0, 2 * sz, P.crate, (dv > 0 ? 0.03 : -0.02)); }
  return top;
}
function civicFlag(L, P, u, v, top) {                              // the Cross of Burgundy on a pole from the roof
  L.put(u - B * 0.12, v - B * 0.12, u + B * 0.12, v + B * 0.12, top - B, top + 4 * B, P.door); L.put(u + B * 0.12, v - 0.03, u + 2.4 * B, v + 0.03, top + 2.2 * B, top + 4 * B, P.flag); for (let i = 0; i < 5; i++) { const a = u + B * (0.2 + i * 0.44), h = B * 0.36; L.put(a, v - 0.05, a + B * 0.44, v + 0.05, top + 2.2 * B + i * h, top + 2.2 * B + (i + 1) * h, P.flag_cross); L.put(a, v - 0.05, a + B * 0.44, v + 0.05, top + 4 * B - (i + 1) * h, top + 4 * B - i * h, P.flag_cross); }
}
function buildCivic(p, H, rule) {
  const P = VOX.props.civic, L = lay(p, 0.1), jit = ((hash(p.sprite) % 3) - 1) * 0.008, wall = rule.wallHex || P[rule.walls || 'white'], pil = P[rule.pillars || 'pillar'], wood = P.wood;
  if (rule.warehouse) { const top = civicWarehouse(L, P, H, jit, wall); if (rule.flag) civicFlag(L, P, L.L / 2, L.W / 2, top); return; }
  const Hb = snapB(Math.max(6 * B, Math.min(H * 0.6, 12 * B))), yb = snapB(Hb * (rule.high ? 0.62 : 0.5)), ad = rule.arcade ? (L.W < 14 * B ? 2 * B : 3 * B) : 0, f = L.W - ad, m = L.L / 2;
  const open = rule.loggia || rule.gallery, F = rule.arcade && open ? f : L.W;   // the upper floor's front wall
  const n = Math.max(2, Math.round(L.L / ((rule.high ? 5 : 4) * B))), bw = L.L / n, pw = rule.high ? 1.5 * B : B;
  L.put(0, 0, L.L, f, 0, Hb, wall, jit); L.put(-0.03, -0.03, L.L + 0.03, f + 0.03, 0, B * 0.5, P.stone_wall, -0.04);
  const arches = (y0, y1, c, head) => {                             // a row of arches from y0 to y1: pillars, capitals, a head over them, a haunch each side of every opening
    for (let k = 0; k <= n; k++) {
      const a = Math.max(0, k * bw - pw / 2), b = Math.min(L.L, k * bw + pw / 2);
      L.put(a, L.W - pw, b, L.W, y0, y1 - B, c); L.put(a - B * 0.15, L.W - pw - B * 0.15, b + B * 0.15, L.W + B * 0.15, y1 - 1.75 * B, y1 - 1.5 * B, c, -0.05);
      if (k < n) { const e1 = (k + 1) * bw - pw / 2; const hw = Math.min(B, (e1 - b) / 2 - B * 0.25); L.put(b, L.W - pw, b + hw, L.W, y1 - 1.5 * B, y1 - B, head); L.put(e1 - hw, L.W - pw, e1, L.W, y1 - 1.5 * B, y1 - B, head); L.put(b, L.W - pw, b + hw * 0.5, L.W, y1 - 2 * B, y1 - 1.5 * B, head); L.put(e1 - hw * 0.5, L.W - pw, e1, L.W, y1 - 2 * B, y1 - 1.5 * B, head); }   // two haunches a side: each opening closes in a stepped arch (QA 2026-12-21)
    }
    L.put(0, L.W - pw, L.L, L.W, y1 - B, y1, head, jit); L.put(L.L - pw, f, L.L, L.W - pw, y1 - B, y1, head, jit);
  };
  if (rule.arcade) {
    const archHead = /stone/.test(rule.pillars || '') ? pil : wall;   // stone pillars carry stone arches, as the concept's palace (QA 2026-12-21: a white head over grey posts read as no arches)
    L.put(0, f, L.L, L.W, 0, B * 0.25, P.paving); arches(B * 0.25, yb, pil, archHead);
    L.put(m - B, f, m + B, f + 0.02, B * 0.25, yb - B * 1.25, P.door);                                   // the door, back under the arcade
    for (let k = 0; k < n; k++) if (Math.abs((k + 0.5) * bw - m) > 2 * B) L.put((k + 0.5) * bw - B * 0.5, f, (k + 0.5) * bw + B * 0.5, f + 0.02, yb * 0.3, yb * 0.3 + 1.5 * B, P.dark);
    L.put(0, f, L.L, L.W + (rule.gallery ? B * 0.25 : 0), yb, yb + B * 0.25, rule.gallery ? wood : wall);   // the floor over the arcade
    if (rule.loggia) { arches(yb + B * 0.25, Hb, pil, archHead); if (rule.rail) for (let k = 0; k < n; k++) L.put(k * bw + pw / 2, L.W - B * 0.6, (k + 1) * bw - pw / 2, L.W - B * 0.4, yb + B * 0.25, yb + B * 1.1, wood); }
    else if (rule.gallery) {                                        // a wooden gallery: posts to the eaves, a rail, a beam under the roof
      for (let k = 0; k <= n; k++) { const a = Math.min(L.L - B * 0.4, Math.max(0, k * bw - B * 0.2)); L.put(a, L.W - B * 0.15, a + B * 0.4, L.W + B * 0.25, yb + B * 0.25, Hb, wood); }
      L.put(0, L.W, L.L, L.W + B * 0.2, yb + B * 1.1, yb + B * 1.3, wood, -0.04); L.put(0, L.W, L.L, L.W + B * 0.2, Hb - B * 0.4, Hb, wood, -0.04);
      for (let u = B * 0.5; u < L.L - B * 0.3; u += B * 0.75) L.put(u, L.W + B * 0.05, u + B * 0.2, L.W + B * 0.2, yb + B * 0.25, yb + B * 1.1, wood, 0.04);
    } else L.put(0, f, L.L, L.W, yb + B * 0.25, Hb, wall, jit);
  }
  for (let k = 0; k < n; k++) {                                     // the upper floor: a door or window to every bay
    const c = (k + 0.5) * bw, mid = Math.abs(c - m) < bw * 0.6;
    if (rule.arms && mid && n % 2) continue;
    if (rule.single) {                                              // one tall floor: a barred window high in each bay, none over the door
      if (!mid) { L.put(c - B * 0.6, F, c + B * 0.6, F + 0.02, Hb * 0.45, Hb * 0.45 + 2 * B, P.dark); for (const d of [-0.3, 0, 0.3]) L.put(c + d * B - 0.02, F + 0.02, c + d * B + 0.02, F + 0.04, Hb * 0.45, Hb * 0.45 + 2 * B, P.pillar); }
      continue;
    }
    L.put(c - B * 0.5, F, c + B * 0.5, F + 0.02, yb + B * 0.5, Math.min(Hb - B, yb + 2.75 * B), P.dark);
    if (rule.balconies === 'each') { L.put(c - B, F, c + B, F + B * 0.6, yb + B * 0.25, yb + B * 0.45, wood); L.put(c - B, F + B * 0.45, c + B, F + B * 0.6, yb + B * 0.45, yb + B * 1.2, wood, 0.03); }
    if (!rule.arcade && !mid) { L.put(c - B * 0.5, F, c + B * 0.5, F + 0.02, yb * 0.35, yb * 0.35 + 1.5 * B, P.dark); if (rule.bars) for (const d of [-0.25, 0.25]) L.put(c + d * B - 0.02, F + 0.02, c + d * B + 0.02, F + 0.04, yb * 0.35, yb * 0.35 + 1.5 * B, P.stone_wall); }
  }
  if (!rule.arcade) {                                               // the door on the street: in a stone frame, or a heavy plain one
    const dw = rule.portal ? B * 1.1 : B * 0.9, dh = Math.min(yb - B * 0.5, 3.5 * B);
    if (rule.portal) { L.put(m - dw - B * 0.5, F, m + dw + B * 0.5, F + B * 0.3, 0, dh + B * 0.75, P.arms, -0.03); L.put(m - dw - B * 0.75, F, m + dw + B * 0.75, F + B * 0.4, dh + B * 0.75, dh + B, P.arms, -0.06); }
    L.put(m - dw, F + (rule.portal ? B * 0.3 : 0), m + dw, F + (rule.portal ? B * 0.3 : 0) + 0.02, 0, dh, P.door);
    if (rule.single) { L.put(m - dw - B * 0.3, F, m + dw + B * 0.3, F + B * 0.15, dh, dh + B * 0.4, P.pillar, -0.05); for (const a of [-0.5, 0.5]) for (const y of [0.25, 0.5, 0.75]) L.put(m + a * dw - 0.03, F + 0.02, m + a * dw + 0.03, F + 0.05, dh * y - 0.03, dh * y + 0.03, P.pillar); }   // a studded door under a stone lintel
  }
  if (rule.balconies === 'boxes') for (const d of [-1, 1]) {        // two closed wooden balconies, each under its own strip of tile, either side of the arms
    const a = d < 0 ? B : m + 1.5 * B, b = d < 0 ? m - 1.5 * B : L.L - B, o = F + B;
    L.put(a, F, b, o, yb + B * 0.25, yb + B * 0.5, wood); L.put(a, o - B * 0.2, b, o, yb + B * 0.5, yb + B * 1.3, wood, 0.03);
    for (let u = a; u <= b - B * 0.25 + 1e-6; u += (b - a - B * 0.25) / Math.max(1, Math.round((b - a) / (2 * B)))) L.put(u, o - B * 0.25, u + B * 0.25, o, yb + B * 0.5, Hb - B * 0.75, wood, -0.03);
    L.put(a - B * 0.25, F, b + B * 0.25, o + B * 0.4, Hb - B * 0.75, Hb - B * 0.4, VOX.roofs.tile); L.put(a - B * 0.25, F, b + B * 0.25, o - B * 0.2, Hb - B * 0.4, Hb, VOX.roofs.tile, -0.045);
  }
  if (rule.arms) L.put(m - B * 0.75, F, m + B * 0.75, F + B * 0.15, yb + B * 0.6, Math.min(Hb - B * 0.5, yb + 2.6 * B), P.arms, -0.02);   // the arms, carved in stone
  for (const fy of rule.single ? [1] : [0, 1]) for (const fv of [0.3, 0.7]) { const v = f * fv, y = fy ? yb + B * 0.5 : yb * 0.35; L.put(L.L, v - B * 0.5, L.L + 0.02, v + B * 0.5, y, y + 1.5 * B, P.dark); }   // the end wall's windows
  const top = roofOn(L, 0, 0, L.L, L.W, Hb, { hip: rule.hip, wall, jit });
  if (rule.dormer) { L.put(m - B, L.W - 3.5 * B, m + B, L.W - 1.5 * B, Hb + B, Hb + 2.5 * B, wall); L.put(m - B * 0.4, L.W - 1.5 * B, m + B * 0.4, L.W - 1.5 * B + 0.02, Hb + 1.4 * B, Hb + 2.2 * B, P.dark); L.put(m - 1.25 * B, L.W - 3.75 * B, m + 1.25 * B, L.W - 1.25 * B, Hb + 2.5 * B, Hb + 3 * B, VOX.roofs.tile, -0.03); }
  if (rule.flag) civicFlag(L, P, m + (rule.dormer ? 0 : L.L * 0.2), L.W / 2, top);
  if (rule.bellgable) {                                             // the Cabildo's bell: a stone gable on the front eaves, a cross on it
    L.put(m - 1.5 * B, L.W - B * 0.75, m + 1.5 * B, L.W, Hb, Hb + 3.5 * B, P.stone_wall); L.put(m - B, L.W - B * 0.75, m + B, L.W, Hb + 3.5 * B, Hb + 4.25 * B, P.stone_wall, -0.03);
    L.put(m - B * 0.7, L.W, m + B * 0.7, L.W + 0.02, Hb + B, Hb + 3 * B, P.dark); L.put(m - B * 0.35, L.W + 0.02, m + B * 0.35, L.W + 0.04, Hb + 1.4 * B, Hb + 2.4 * B, P.bell);
    crossAt(L, m, L.W - B * 0.4, Hb + 4.25 * B, P.stone_wall, true);   // its arms along the gable, which stands in the long front (Daniel, 2026-12-21: the cross 'goes in other direction' to the facade)
  }
  if (rule.belfry) {                                                // a small bell turret on the ridge, under a pointed cap of tile
    const v = L.W / 2, y = top - B; L.put(m - B, v - B, m + B, v + B, y, y + 3 * B, wall); L.put(m - B * 0.4, v + B, m + B * 0.4, v + B + 0.02, y + 1.4 * B, y + 2.6 * B, P.dark); L.put(m + B, v - B * 0.4, m + B + 0.02, v + B * 0.4, y + 1.4 * B, y + 2.6 * B, P.dark);
    L.put(m - B * 0.2, v + B + 0.02, m + B * 0.2, v + B + 0.04, y + 1.6 * B, y + 2.3 * B, P.bell);
    L.put(m - 1.4 * B, v - 1.4 * B, m + 1.4 * B, v + 1.4 * B, y + 3 * B, y + 3.5 * B, VOX.roofs.tile); L.put(m - B * 0.9, v - B * 0.9, m + B * 0.9, v + B * 0.9, y + 3.5 * B, y + 4 * B, VOX.roofs.tile, -0.045); L.put(m - B * 0.4, v - B * 0.4, m + B * 0.4, v + B * 0.4, y + 4 * B, y + 4.5 * B, VOX.roofs.tile);
  }
}
function buildChurch(p, H, rule) {                                  // with 'house', the Company's: the church keeps the far part of the plot and a white house with balconies stands against its near side
  if (!rule.house) { buildChurchCore(p, H, rule); return churchExtras(p, H, rule); }
  const alongX = p.w >= p.d, k = 0.62;
  const ch = alongX ? { ...p, d: p.d * k, along: true } : { ...p, w: p.w * k, along: false };
  buildChurchCore(ch, H, rule); churchExtras(ch, H, rule);
  const ho = alongX ? { ...p, r: p.r + p.d * k, d: p.d * (1 - k), w: p.w * 0.72, along: true, e: 0.05 } : { ...p, c: p.c + p.w * k, w: p.w * (1 - k), d: p.d * 0.72, along: false, e: 0.05 };
  buildCivic(ho, H * 0.5, { balconies: 'each' });
}
function churchExtras(p, H, rule) {                                 // what tells one two-tower church from another: a pediment on columns, spires, little tiled roofs over the side chapels
  const P = Object.assign({}, VOX.props.church, rule.walls ? { wall: VOX.props.church[rule.walls] } : {}), L = lay(p, 0.1);
  const tw = snapB(Math.min(Math.max(L.W * 0.3, 3 * B), 10 * B)), Hn = snapB(H * (P.nave || 0.6)), f0 = tw, f1 = L.W - tw, fm = (f0 + f1) / 2, top = Hn + B;
  if (rule.pediment) {
    for (let i = 0; i < 3; i++) L.put(L.L - B, f0 + (fm - f0) * i / 3 - (i ? 0 : B * 0.25), L.L + B * 0.3, f1 - (f1 - fm) * i / 3 + (i ? 0 : B * 0.25), top + i * B * 0.75, top + (i + 1) * B * 0.75, P.wall, -0.03 * (i + 1));
    for (const d of [-1, 1]) L.put(L.L, fm + d * (f1 - fm) * 0.65 - B * 0.25, L.L + B * 0.3, fm + d * (f1 - fm) * 0.65 + B * 0.25, 0, top, P.wall, -0.05);
  }
  if (rule.spires) { const Ht = Math.max(snapB(H), Hn + 5 * B); let y = Ht + B * 0.5; for (let w = tw / 2 - B * 0.25; w > B * 0.4; w -= B * 0.75) y += B;
    for (const v of [L.W - tw / 2, tw / 2]) { L.put(L.L - tw / 2 - B * 0.3, v - B * 0.3, L.L - tw / 2 + B * 0.3, v + B * 0.3, y, y + 2 * B, P.cap, -0.04); L.put(L.L - tw / 2 - B * 0.15, v - B * 0.15, L.L - tw / 2 + B * 0.15, v + B * 0.15, y + 2 * B, y + 3.5 * B, P.cap, -0.07); } }
  if (rule.chapels) for (let u = 2 * B; u < L.L - tw - 2 * B; u += 4 * B) { L.put(u + B, L.W - B, u + 4 * B, L.W + B * 0.75, Hn * 0.38, Hn * 0.38 + B * 0.5, VOX.roofs.tile); L.put(u + B, L.W - B, u + 4 * B, L.W + B * 0.2, Hn * 0.38 + B * 0.5, Hn * 0.38 + B, VOX.roofs.tile, -0.045); L.put(u + B, L.W - B * 0.5, u + 4 * B, L.W + B * 0.5, 0, Hn * 0.38, P.wall, -0.02); }
}
function buildConvent(p, H, rule) {                                 // four wings round a cloister yard, a chapel's bell gable at one corner of the front
  if (rule.huerta) return buildHuerta(p, H, rule);
  const P = VOX.props.convent, L = lay(p, 0.1), wd = snapB(Math.min(Math.max(L.W * 0.28, 3 * B), 6 * B));
  if (L.W - 2 * wd < 3 * B || L.L - 2 * wd < 3 * B) return buildCivic(p, H, {});
  const jit = ((hash(p.sprite) % 5) - 2) * 0.012, Hc = snapB(H * (P.rise || 0.6));
  const wing = (u0, v0, u1, v1, along) => { const q = L.w(u0, v0, u1, v1); return roofed(q[0], q[1], q[2], q[3], Hc, 'tile', P.wall, jit, false, { along: along ? L.alongX : !L.alongX }); };
  wing(0, 0, L.L, wd, true); wing(0, L.W - wd, L.L, L.W, true);
  wing(0, wd, wd, L.W - wd, false); const Hb = wing(L.L - wd, wd, L.L, L.W - wd, false);
  L.put(wd, wd, L.L - wd, L.W - wd, 0, B * 0.25, rule.garden ? P.garden : P.yard);                     // the yard: paved, or a kitchen garden
  const cu = L.L / 2, cv = L.W / 2;
  if (rule.garden) { for (let k = 0; k < 4; k++) L.put(cu + ((k & 1) ? B * 0.5 : -1.75 * B), cv + ((k & 2) ? B * 0.5 : -1.75 * B), cu + ((k & 1) ? 1.75 * B : -B * 0.5), cv + ((k & 2) ? 1.75 * B : -B * 0.5), B * 0.25, B * 0.75, P.plants, (k % 2) * 0.04); }
  else { L.put(cu - B, cv - B, cu + B, cv + B, B * 0.25, B, P.stone); L.put(cu - B * 0.5, cv - B * 0.5, cu + B * 0.5, cv + B * 0.5, B, B * 1.1, '#3f8fb8'); }
  for (let u = wd + B; u < L.L - wd - B; u += 2 * B) { L.put(u, L.W - wd - B * 0.25, u + B * 0.5, L.W - wd, 0, snapB(Hb * 0.6), P.stone); L.put(u, wd, u + B * 0.5, wd + B * 0.25, 0, snapB(Hb * 0.6), P.stone); }   // the cloister's posts
  for (let u = 2 * B; u < L.L - 2 * B; u += 3 * B) L.put(u, L.W, u + B * 0.75, L.W + 0.02, Hb * 0.5, Hb * 0.5 + 1.25 * B, P.dark);   // small high windows on the street
  L.put(L.L / 2 - B, L.W, L.L / 2 + B, L.W + 0.02, 0, Math.min(4 * B, Hb * 0.7), P.door);
  if (rule.nobell) return;
  const g0 = L.W - wd, top = Hc + 3 * B;                             // the bell gable, on the end the camera sees
  L.put(L.L - B * 0.5, g0, L.L, L.W, 0, top, P.wall, jit + 0.03); L.put(L.L - B * 0.5, g0 + B, L.L, L.W - B, top, top + B, P.wall, jit + 0.03);
  L.put(L.L, (g0 + L.W) / 2 - B * 0.5, L.L + 0.02, (g0 + L.W) / 2 + B * 0.5, top - 2 * B, top - B * 0.5, P.dark);
  crossAt(L, L.L - B * 0.25, (g0 + L.W) / 2, top + B, P.door);
}
/* The harbour */
function cratesAt(x, z, y, P) {                                     // three crates, two below and one on them
  box(x, y, z, x + 1.5 * B, y + 1.5 * B, z + 1.5 * B, P.wood, 0.02); box(x + 1.75 * B, y, z + B * 0.25, x + 3 * B, y + 1.25 * B, z + 1.5 * B, P.wood, -0.03);
  box(x + B * 0.75, y + 1.5 * B, z + B * 0.25, x + 2 * B, y + 2.5 * B, z + 1.25 * B, P.wood, 0.05);
  box(x, y + B * 0.9, z + 1.5 * B, x + 1.5 * B, y + B * 1.1, z + 1.5 * B + 0.02, P.band); box(x + B * 0.75, y + B * 1.9, z + 1.25 * B, x + 2 * B, y + B * 2.1, z + 1.25 * B + 0.02, P.band);
}
function barrelAt(x, z, y, P, j = 0) {                              // a cask on end: round as blocks allow (its corners cut), two hoops, a lid
  const s = B * 1.25, c = B * 0.28, h = B * 2;
  box(x + c, y, z, x + s - c, y + h, z + s, P.wood, j); box(x, y, z + c, x + s, y + h, z + s - c, P.wood, j);
  for (const f of [0.2, 0.7]) { box(x + c - 0.01, y + h * f, z - 0.01, x + s - c + 0.01, y + h * f + B * 0.2, z + s + 0.01, P.hoop); box(x - 0.01, y + h * f, z + c - 0.01, x + s + 0.01, y + h * f + B * 0.2, z + s - c + 0.01, P.hoop); }
  box(x + c, y + h, z + c, x + s - c, y + h + 0.02, z + s - c, P.wood, j + 0.1);
}
function buildQuay(p) {                                             // a plank deck on piles, bollards along one edge, a few crates
  const P = VOX.props.quay, x0 = p.c + 0.05, x1 = p.c + p.w - 0.05, z0 = p.r + 0.05, z1 = p.r + p.d - 0.05, y = (P.deck_blocks || 2) * B, alongX = p.w >= p.d;
  for (let x = x0; x < x1 - 1e-6; x += B) box(x, y - B * 0.5, z0, Math.min(x1, x + B), y, z1, P.plank, ((Math.round(x / B) % 3) - 1) * 0.025);
  const n = Math.max(1, Math.round((x1 - x0) / (3 * B)));
  for (let k = 0; k <= n; k++) for (const z of [z0, z1 - B * 0.5]) { const x = x0 + (x1 - x0 - B * 0.5) * k / n; box(x, -0.5, z, x + B * 0.5, y + (z === z0 ? 0 : B * 0.75), z + B * 0.5, P.pile); }
  cratesAt(alongX ? x0 + (x1 - x0) * 0.3 : (x0 + x1) / 2 - 1.5 * B, alongX ? (z0 + z1) / 2 - B : z0 + (z1 - z0) * 0.3, y, VOX.props.crates);
}
function buildCrane(p, H, rule) {                                   // the treadwheel crane: a timber frame, the great wheel on it, the jib, a load on the rope. With 'legs', the cabria: three legs meeting over the load
  const P = VOX.props.crane, cx = p.c + p.w / 2, cz = p.r + p.d / 2, top = clampH(H, P), t = B * 0.5, crate = VOX.props.crates.wood;
  if (rule.legs) {
    for (const [dx, dz] of [[-1, 0.6], [1, 0.6], [0, -1]]) for (let i = 0; i < 5; i++) { const f = 1 - i / 5, x = cx + dx * 1.75 * B * f, z = cz + dz * 1.75 * B * f; box(x - t / 2, top * i / 5, z - t / 2, x + t / 2, top * (i + 1) / 5 + 0.02, z + t / 2, P.wood, (i % 2) * 0.03 - (dz < 0 ? 0.05 : 0)); }
    box(cx - t, top, cz - t, cx + t, top + t, cz + t, P.rope, -0.1); box(cx - 0.03, B * 1.75, cz + B * 0.3, cx + 0.03, top, cz + B * 0.36, P.rope); box(cx - B * 0.6, B * 0.5, cz - B * 0.3, cx + B * 0.6, B * 1.75, cz + B * 0.9, crate, 0.04);
    return;
  }
  const fh = 3 * B, s = 1.4 * B, wy = fh + B * 0.4, r = Math.min(1.75 * B, (top - wy) / 2), z0 = cz + s - B * 0.2, z1 = cz + s + B * 0.4;
  for (const a of [-1, 1]) for (const b of [-1, 1]) box(cx + a * s - t / 2, 0, cz + b * s - t / 2, cx + a * s + t / 2, fh, cz + b * s + t / 2, P.wood);
  box(cx - s - t, fh, cz - s - t, cx + s + t, wy, cz + s + t, P.wheel, -0.04);
  for (const b of [-1, 1]) box(cx - s, fh * 0.45, cz + b * s - 0.05, cx + s, fh * 0.6, cz + b * s + 0.05, P.wood, -0.05);
  box(cx - r * 0.45, wy, z0, cx + r * 0.45, wy + 2 * r, z1, P.wheel); box(cx - r, wy + r * 0.55, z0, cx + r, wy + r * 1.45, z1, P.wheel); box(cx - r * 0.8, wy + r * 0.2, z0, cx + r * 0.8, wy + r * 1.8, z1, P.wheel, 0.03);   // the wheel, on edge toward the eye
  box(cx - r * 0.9, wy + r - B * 0.12, z1, cx + r * 0.9, wy + r + B * 0.12, z1 + 0.02, P.wood, -0.06); box(cx - B * 0.12, wy + r * 0.1, z1, cx + B * 0.12, wy + r * 1.9, z1 + 0.02, P.wood, -0.06); box(cx - B * 0.3, wy + r - B * 0.3, z1, cx + B * 0.3, wy + r + B * 0.3, z1 + 0.05, P.wood, -0.1);
  for (let i = 0; i < 5; i++) box(cx + s * 0.5 + i * B * 0.75, wy + B * 0.5 + i * B * 0.55, cz - t / 2, cx + s * 0.5 + (i + 1) * B * 0.75 + 0.05, wy + B + i * B * 0.55, cz + t / 2, P.wood, -0.03);   // the jib
  const jx = cx + s * 0.5 + 4.6 * B * 0.75, jy = wy + B * 0.5 + 4 * B * 0.55;
  box(jx - 0.03, B * 2, cz - 0.03, jx + 0.03, jy, cz + 0.03, P.rope); box(jx - B * 0.6, B * 0.75, cz - B * 0.6, jx + B * 0.6, B * 2, cz + B * 0.6, crate, 0.03);
}
function buildShipyard(p, H) {                                      // a hull on the stocks: keel, stem and stern posts, ribs, the lower planks on, props, timber by
  const P = VOX.props.shipyard, L = lay(p, 0.15), c = L.W * 0.45, hw = Math.min(L.W * 0.3, 2.5 * B), u0 = B, u1 = L.L - B, top = Math.min(snapB(H * 0.6), 5 * B);
  L.put(0, 0, L.L, L.W, 0, B * 0.25, P.slip);
  for (let u = 0; u < L.L - 1e-6; u += 3 * B) L.put(u, c - hw - B, u + B * 0.5, c + hw + B, B * 0.25, B * 0.5, P.wood, -0.05);            // the stocks
  L.put(u0, c - B * 0.25, u1, c + B * 0.25, B * 0.5, B, P.wood, -0.03); L.put(u1 - B * 0.5, c - B * 0.25, u1, c + B * 0.25, B, top + B, P.wood, -0.03); L.put(u0, c - B * 0.25, u0 + B * 0.5, c + B * 0.25, B, top + B * 0.5, P.wood, -0.03);
  for (let u = u0 + B; u < u1 - B + 1e-6; u += 1.5 * B) {
    const s = Math.min(1, Math.min(u - u0, u1 - u) / (2.5 * B)), w = hw * (0.55 + 0.45 * s);
    for (const d of [-1, 1]) { L.put(u, c + d * w - B * 0.15, u + B * 0.3, c + d * w + B * 0.15, B, top, P.rib); L.put(u, Math.min(c, c + d * w), u + B * 0.3, Math.max(c, c + d * w), B * 0.75, B, P.rib); }
  }
  for (let i = 0; i < 4; i++) L.put(u0 + B * (1.5 + i * 0.7), c + hw - B * 0.05, u1 - B * (1.5 + i * 1.5), c + hw + B * 0.2, B + i * B * 0.7, B + (i + 1) * B * 0.7, P.plank, (i % 2) * 0.05);   // the lower strakes on, on the side that is seen
  L.put(u1, c - B * 0.25, u1 + B * 0.5, c + B * 0.25, top * 0.6, top + 1.5 * B, P.wood, -0.03);   // the stem, raking forward
  for (let u = u0 + 2 * B; u < u1 - B; u += 4 * B) L.put(u, c + hw + B * 0.2, u + B * 0.3, c + hw + B * 1.2, B * 0.25, 2 * B, P.wood);     // props
  if (L.W - c - hw > 3.5 * B) { const s = L.w(B, L.W - 2.5 * B, Math.min(L.L - B, 6 * B), L.W - B * 0.5); stack(s[0], s[1], s[2], s[3], VOX.props.stack, true); }
}
/* The small things on a square or a quay */
function buildCannon(p) {                                           // with its shot piled by it
  const x = p.c + p.w / 2, z = p.r + p.d / 2, G = VOX.props.cannon; cannonAt(x, z, 0, true, G);
  for (const [a, b, y] of [[0, 0, 0], [0.35, 0, 0], [0.17, 0.3, 0], [0.17, 0.12, 0.3]]) box(x + B * (0.6 + a), y * B, z + B * (1 + b), x + B * (0.9 + a), (y + 0.3) * B, z + B * (1.3 + b), G.barrel);
}
function buildCart(p) {                                             // a bed with low sides, two wheels, two shafts, a load
  const P = VOX.props.cart, cx = p.c + p.w / 2, cz = p.r + p.d / 2;
  box(cx - 1.5 * B, B, cz - B, cx + 1.5 * B, B * 1.25, cz + B, P.wood); box(cx - 1.5 * B, B * 1.25, cz - B, cx + 1.5 * B, B * 1.9, cz - B * 0.8, P.wood, -0.04); box(cx - 1.5 * B, B * 1.25, cz + B * 0.8, cx + 1.5 * B, B * 1.9, cz + B, P.wood, -0.04);
  for (const d of [-1, 1]) { box(cx - B * 0.85, 0, cz + d * B * 1.1 - B * 0.12, cx + B * 0.85, B * 1.7, cz + d * B * 1.1 + B * 0.12, P.wheel); box(cx + 1.5 * B, B * 0.9, cz + d * B * 0.7 - B * 0.1, cx + 3 * B, B * 1.1, cz + d * B * 0.7 + B * 0.1, P.wood, -0.06); }
  box(cx - B, B * 1.25, cz - B * 0.6, cx + B * 0.4, B * 1.8, cz + B * 0.6, P.load);
}
function buildCrates(p) { cratesAt(p.c + p.w / 2 - 1.5 * B, p.r + p.d / 2 - B * 0.75, 0, VOX.props.crates); }
function buildBarrels(p) {                                          // two casks on end and one on its side
  const P = VOX.props.barrels, x = p.c + p.w / 2, z = p.r + p.d / 2, c = B * 0.28, s = B * 1.25;
  barrelAt(x - 1.5 * B, z - 1.4 * B, 0, P); barrelAt(x + B * 0.1, z - 1.5 * B, 0, P, 0.03);
  box(x - 1.2 * B, c, z + B * 0.2, x + B * 0.9, s - c, z + B * 0.2 + s, P.wood, -0.03); box(x - 1.2 * B, 0, z + B * 0.2 + c, x + B * 0.9, s, z + B * 0.2 + s - c, P.wood, -0.03);
  for (const f of [0.2, 0.75]) box(x - 1.2 * B + 2.1 * B * f, -0.01, z + B * 0.2 + c - 0.01, x - 1.2 * B + 2.1 * B * f + B * 0.2, s + 0.01, z + B * 0.2 + s - c + 0.01, P.hoop);
}
function buildAnchor(p) {                                           // an anchor stood up in the sand: shank, wooden stock under the ring, arms curving up to their flukes, a coil of rope
  const P = VOX.props.anchor, x = p.c + p.w / 2, z = p.r + p.d / 2, t = B * 0.3, h = 3.5 * B;
  box(x - t / 2, B * 0.3, z - t / 2, x + t / 2, h, z + t / 2, P.iron); box(x - B * 0.3, h, z - t / 2, x + B * 0.3, h + B * 0.5, z + t / 2, P.iron, 0.05);
  box(x - 1.25 * B, h - B * 0.6, z - t * 0.6, x + 1.25 * B, h - B * 0.3, z + t * 0.6, P.wood);
  box(x - 1.1 * B, B * 0.3, z - t / 2, x + 1.1 * B, B * 0.6, z + t / 2, P.iron);
  for (const d of [-1, 1]) { box(x + d * 1.1 * B - t / 2, B * 0.3, z - t / 2, x + d * 1.1 * B + t / 2, B * 1.1, z + t / 2, P.iron); box(x + d * 1.4 * B - t / 2, B * 0.9, z - t * 0.8, x + d * 1.4 * B + t / 2, B * 1.6, z + t * 0.8, P.iron, 0.05); box(x + d * 1.25 * B - t / 2, B * 0.9, z - t / 2, x + d * 1.4 * B, B * 1.1, z + t / 2, P.iron); }
  box(x - B * 0.2, 0, z + B * 0.6, x + 1.4 * B, B * 0.3, z + 1.5 * B, P.rope); box(x + B * 0.1, 0, z + B * 0.4, x + 1.1 * B, B * 0.3, z + 1.7 * B, P.rope); box(x + B * 0.3, B * 0.3, z + B * 0.75, x + B * 0.9, B * 0.5, z + 1.35 * B, P.rope, -0.05);
}
function buildBarricade(p) {                                        // the trench of pipes: wine casks stood in a row and filled with earth
  const P = VOX.props.barrels, alongX = p.w >= p.d, len = alongX ? p.w : p.d, n = Math.max(2, Math.floor(len / (1.5 * B)));
  for (let k = 0; k < n; k++) {
    const a = (alongX ? p.c : p.r) + (len - 1.25 * B) * k / (n - 1), m = (alongX ? p.r + p.d / 2 : p.c + p.w / 2) - B * 0.6, x = alongX ? a : m, z = alongX ? m : a;
    barrelAt(x, z, 0, P, ((k % 3) - 1) * 0.03); box(x + B * 0.15, B * 1.75, z + B * 0.15, x + B * 1.1, B * 1.95, z + B * 1.1, P.earth);
  }
  for (let k = 0; k < n; k++) {                                     // earth thrown up behind the casks, stakes set before them
    const a = (alongX ? p.c : p.r) + (len - 1.25 * B) * k / (n - 1), m = alongX ? p.r + p.d / 2 : p.c + p.w / 2;
    if (alongX) { box(a, 0, m - 1.6 * B, a + 1.4 * B, B * 0.5, m - B * 0.6, P.earth, -0.03); box(a + B * 0.4, 0, m + B, a + B * 0.65, B * (0.9 + (k % 2) * 0.4), m + 1.25 * B, VOX.props.fence.wood); }
    else { box(m - 1.6 * B, 0, a, m - B * 0.6, B * 0.5, a + 1.4 * B, P.earth, -0.03); box(m + B, 0, a + B * 0.4, m + 1.25 * B, B * (0.9 + (k % 2) * 0.4), a + B * 0.65, VOX.props.fence.wood); }
  }
}
function wellAt(L, u, v, stone, wood) {                           // a small well: a stone ring, water, a beam on two posts
  L.put(u - B * 0.75, v - B * 0.75, u + B * 0.75, v + B * 0.75, 0, B, stone); L.put(u - B * 0.45, v - B * 0.45, u + B * 0.45, v + B * 0.45, B, B * 1.05, '#3f8fb8');
  L.put(u - B * 0.95, v - B * 0.1, u - B * 0.75, v + B * 0.1, 0, 2.5 * B, wood); L.put(u + B * 0.75, v - B * 0.1, u + B * 0.95, v + B * 0.1, 0, 2.5 * B, wood); L.put(u - B * 0.95, v - B * 0.1, u + B * 0.95, v + B * 0.1, 2.5 * B, 2.7 * B, wood);
}
function bellcoteAt(L, u, v0, v1, y, h, P) {                        // a slab of wall over a gable end with a bell in it and a cross on it; the face at u is seen
  const c = (v0 + v1) / 2; L.put(u - B * 0.6, v0, u, v1, y, y + h, P.wall, 0.02); L.put(u - B * 0.6, v0 + B * 0.4, u, v1 - B * 0.4, y + h, y + h + B * 0.6, P.wall, 0.02);
  L.put(u, c - B * 0.45, u + 0.02, c + B * 0.45, y + h * 0.3, y + h * 0.85, P.dark); L.put(u + 0.02, c - B * 0.22, u + 0.04, c + B * 0.22, y + h * 0.45, y + h * 0.75, '#b08a3a');
  crossAt(L, u - B * 0.3, c, y + h + B * 0.6, P.door);
}
function buildHuerta(p, H) {                                        // the convent with its kitchen garden: a long house with a wooden gallery, a bell over one end, beds, trees and a well inside a low wall
  const P = VOX.props.convent, L = lay(p, 0.1), hd = snapB(Math.max(3 * B, L.W * 0.36)), Hc = snapB(Math.min(Math.max(H * 0.55, 6 * B), 9 * B)), yb = snapB(Hc / 2), wood = P.wood, e = L.L - 2 * B;
  L.put(0, 0, L.L, hd, 0, Hc, P.wall);
  L.put(0, hd, e, hd + B, yb, yb + B * 0.25, wood); L.put(0, hd + B * 0.8, e, hd + B, yb + B, yb + B * 1.2, wood, -0.04);
  for (let u = 0; u <= e - B * 0.3 + 1e-6; u += (e - B * 0.3) / Math.max(1, Math.round(e / (3 * B)))) L.put(u, hd + B * 0.7, u + B * 0.3, hd + B, 0, Hc, wood);
  for (let u = 1.5 * B; u < e - B; u += 3 * B) { L.put(u - B * 0.4, hd, u + B * 0.4, hd + 0.02, yb + B * 0.4, yb + 2 * B, P.dark); L.put(u - B * 0.4, hd, u + B * 0.4, hd + 0.02, B * 0.3, 2 * B, P.dark); }
  const top = roofOn(L, 0, 0, L.L, hd + B, Hc, { wall: P.wall });
  bellcoteAt(L, L.L, (hd + B) / 2 - B, (hd + B) / 2 + B, top - B, 3 * B, P); L.put(L.L, hd / 2 - B * 0.6, L.L + 0.02, hd / 2 + B * 0.6, 0, 2.5 * B, P.door);
  const g0 = hd + 1.5 * B;
  L.put(0, g0, L.L, L.W, 0, B * 0.2, P.earth); L.put(0, L.W - B * 0.5, L.L, L.W, 0, 1.5 * B, P.wall, -0.03); L.put(0, g0, B * 0.5, L.W, 0, 1.5 * B, P.wall, -0.03); L.put(L.L - B * 0.5, g0, L.L, L.W, 0, 1.5 * B, P.wall, -0.03);
  for (let u = 1.5 * B; u < L.L * 0.6; u += 2 * B) for (let v = g0 + B; v < L.W - 2.5 * B; v += 2.5 * B) L.put(u, v, u + 1.25 * B, v + 1.75 * B, B * 0.2, B * 0.55, P.plants, (Math.round((u + v) / B) % 2) * 0.05);
  for (const f of [0.72, 0.88]) { const u = L.L * f, v = g0 + (L.W - g0) * 0.35; L.put(u - B * 0.2, v - B * 0.2, u + B * 0.2, v + B * 0.2, 0, 2.5 * B, VOX.trees.trunk); L.put(u - B, v - B, u + B, v + B, 2 * B, 4 * B, VOX.trees.leaves, f > 0.8 ? 0.03 : 0); }
  wellAt(L, L.L * 0.8, L.W - 2.5 * B, P.stone, wood);
}
function buildLazaret(p) {                                          // the lepers' hospital: one long low house with a porch on posts, a bell over one end, a fenced yard with its well
  const P = VOX.props.convent, L = lay(p, 0.1), bd = snapB(Math.max(3 * B, L.W * 0.4)), Hc = 4 * B, wood = P.wood, n = Math.max(2, Math.round(L.L / (3 * B)));
  L.put(0, 0, L.L, bd, 0, Hc, P.wall); L.put(0, bd, L.L, bd + 2 * B, 0, B * 0.25, P.yard);
  for (let k = 0; k <= n; k++) { const u = (L.L - B * 0.4) * k / n; L.put(u, bd + 1.6 * B, u + B * 0.4, bd + 2 * B, 0, Hc, wood); }
  for (let k = 0; k < n; k++) { const u = L.L * (k + 0.5) / n; L.put(u - B * 0.4, bd, u + B * 0.4, bd + 0.02, k % 2 ? B : 0.25 * B, k % 2 ? 2.5 * B : 2.75 * B, k % 2 ? P.dark : P.door); }
  const top = roofOn(L, 0, 0, L.L, bd + 2 * B, Hc, { wall: P.wall });
  bellcoteAt(L, L.L, (bd + 2 * B) / 2 - B, (bd + 2 * B) / 2 + B, top - B, 2.5 * B, P);
  L.put(L.L, bd / 2 - B * 0.6, L.L + 0.02, bd / 2 + B * 0.6, 0, 2.5 * B, P.door);
  for (let u = 0; u < L.L - B * 0.2; u += B * 1.25) L.put(u, L.W - B * 0.3, u + B * 0.25, L.W, 0, 1.5 * B - (Math.round(u / B) % 2) * B * 0.25, wood);
  for (let v = bd + 2.5 * B; v < L.W; v += B * 1.25) L.put(0, v, B * 0.25, v + B * 0.3, 0, 1.5 * B, wood);
  L.put(0, L.W - B * 0.2, L.L, L.W - B * 0.1, B * 0.8, B, wood, -0.04);
  if (L.W - bd > 6 * B) wellAt(L, 2.5 * B, L.W - 2.5 * B, P.stone, wood);
}
function buildCastle(p, H) {                                        // the castle as its picture has it: a mound, a square of curtain wall, a bastion pushed out at each corner with its gun and sentry box, the flag in the yard, a ramp to the gate
  const P = VOX.props.bastion, x0 = p.c + 0.05, x1 = p.c + p.w - 0.05, z0 = p.r + 0.05, z1 = p.r + p.d - 0.05, top = clampH(H * (P.rise || 0.6), P);
  const g = 3 * B, bs = Math.max(5 * B, Math.min(x1 - x0, z1 - z0) * 0.3), h = B * 0.5, md = 3 * B;
  for (let i = 0; i < 4; i++) box(x0 - (3 - i) * B * 0.75, i * md / 4, z0 - (3 - i) * B * 0.75, x1 + (3 - i) * B * 0.75, (i + 1) * md / 4, z1 + (3 - i) * B * 0.75, P.earth, -0.035 * i);   // the mound, in four steps, wider than the walls
  const [a0, c0, a1, c1] = battered(x0 + g, z0 + g, x1 - g, z1 - g, top, P), y = top + B * 0.5;
  box(a0 + B, y, c0 + B, a1 - B, y + 0.02, c1 - B, P.floor); crenels(a0, c0, a1, c1, y, B, P.stone);
  for (const [bx, bz, sx, sz] of [[x0 + h, z0 + h, 1, 1], [x1 - h - bs, z0 + h, -1, 1], [x0 + h, z1 - h - bs, 1, -1], [x1 - h - bs, z1 - h - bs, -1, -1]]) {
    const q = battered(bx, bz, bx + bs, bz + bs, top, P);
    box(q[0] + B, y, q[1] + B, q[2] - B, y + 0.02, q[3] - B, P.floor); crenels(q[0], q[1], q[2], q[3], y, B, P.stone);
    garitaAt(sx > 0 ? q[0] + B : q[2] - B, sz > 0 ? q[1] + B : q[3] - B, y + B * 0.5, P);
    cannonAt((q[0] + q[2]) / 2, (q[1] + q[3]) / 2, y, sz > 0, VOX.props.cannon);
  }
  const cx = (x0 + x1) / 2, cz = (z0 + z1) / 2, F = VOX.props.civic;
  box(cx - B * 0.15, y, cz - B * 0.15, cx + B * 0.15, y + 7 * B, cz + B * 0.15, P.pole); box(cx + B * 0.15, y + 5 * B, cz - 0.03, cx + 2.75 * B, y + 7 * B, cz + 0.03, F.flag);
  for (let i = 0; i < 5; i++) { const a = cx + B * (0.15 + i * 0.52), h = B * 0.4; box(a, y + 5 * B + i * h, cz - 0.05, a + B * 0.52, y + 5 * B + (i + 1) * h, cz + 0.05, F.flag_cross); box(a, y + 7 * B - (i + 1) * h, cz - 0.05, a + B * 0.52, y + 7 * B - i * h, cz + 0.05, F.flag_cross); }
  box(cx - 1.25 * B, h, z1 - g, cx + 1.25 * B, snapB(top * 0.6), z1 - g + 0.03, P.dark); box(cx - 1.75 * B, snapB(top * 0.6), z1 - g, cx + 1.75 * B, snapB(top * 0.6) + B * 0.5, z1 - g + B * 0.25, P.cordon);
  for (let i = 0; i < 3; i++) box(cx - 1.5 * B, 0, z1 - g + i * B, cx + 1.5 * B, h + (2 - i) * B * 0.3, z1 - g + (i + 1) * B, P.cordon, -0.03 * i);   // the ramp
}
function buildBattery(p) {                                          // the low battery: a ring of grey stone with its corners cut, guns in the openings, a guardhouse under tile, shot piled
  const P = VOX.props.bastion, G = VOX.props.cannon, x0 = p.c + 0.08, x1 = p.c + p.w - 0.08, z0 = p.r + 0.08, z1 = p.r + p.d - 0.08, c = Math.min(x1 - x0, z1 - z0) * 0.22, h = 2 * B, st = P.battery;
  box(x0 + c, 0, z0, x1 - c, h, z1, st, -0.03); box(x0, 0, z0 + c, x1, h, z1 - c, st, -0.03); box(x0 + c / 2, 0, z0 + c / 2, x1 - c / 2, h, z1 - c / 2, st, -0.03);
  box(x0 + c + B, h, z0 + B, x1 - c - B, h + 0.03, z1 - B, P.floor); box(x0 + B, h, z0 + c + B, x1 - B, h + 0.03, z1 - c - B, P.floor);
  for (let x = x0 + c; x < x1 - c - 1e-6; x += 3 * B) { const b = Math.min(x1 - c, x + 2 * B); box(x, h, z0, b, h + 1.5 * B, z0 + B, st); box(x, h, z1 - B, b, h + 1.5 * B, z1, st); }
  for (let z = z0 + c; z < z1 - c - 1e-6; z += 3 * B) { const b = Math.min(z1 - c, z + 2 * B); box(x0, h, z, x0 + B, h + 1.5 * B, b, st); box(x1 - B, h, z, x1, h + 1.5 * B, b, st); }
  for (const [a, b] of [[x0 + c / 2, z0 + c / 2], [x1 - c / 2 - 1.5 * B, z0 + c / 2], [x0 + c / 2, z1 - c / 2 - 1.5 * B], [x1 - c / 2 - 1.5 * B, z1 - c / 2 - 1.5 * B]]) box(a, h, b, a + 1.5 * B, h + 1.5 * B, b + 1.5 * B, st, 0.02);
  const gx = x0 + (x1 - x0) * 0.5, gz = z0 + (z1 - z0) * 0.3;
  box(gx - 1.5 * B, h, gz - 1.5 * B, gx + 1.5 * B, h + 3 * B, gz + 1.5 * B, P.white); box(gx - B * 0.4, h, gz + 1.5 * B, gx + B * 0.4, h + 2 * B, gz + 1.5 * B + 0.02, P.dark);
  box(gx - 2 * B, h + 3 * B, gz - 2 * B, gx + 2 * B, h + 3.5 * B, gz + 2 * B, VOX.roofs.tile); box(gx - 1.25 * B, h + 3.5 * B, gz - 1.25 * B, gx + 1.25 * B, h + 4 * B, gz + 1.25 * B, VOX.roofs.tile, -0.045); box(gx - B * 0.5, h + 4 * B, gz - B * 0.5, gx + B * 0.5, h + 4.5 * B, gz + B * 0.5, VOX.roofs.tile);
  cannonAt(x0 + (x1 - x0) * 0.3, z1 - 2.75 * B, h, false, G); cannonAt(x0 + (x1 - x0) * 0.7, z1 - 2.75 * B, h, false, G); cannonAt(x1 - 2.75 * B, z0 + (z1 - z0) * 0.6, h, true, G);
  for (const [a, b, y] of [[0, 0, 0], [0.4, 0, 0], [0.2, 0.35, 0], [0.2, 0.15, 0.3]]) box(gx + B * (2.2 + a), h + y * B, gz + B * b, gx + B * (2.5 + a), h + (y + 0.3) * B, gz + B * (0.3 + b), G.barrel);
}
const SHAPES = { hut: buildHut, ruintower: buildRuinTower, wreck: buildWreck, burntshed: buildBurntShed, row: buildRow, friary: buildFriary, castle: buildCastle, battery: buildBattery, lazaret: buildLazaret, bastion: buildBastion, garita: buildGarita, tower: buildTower, gate: buildGate, rampart: buildRampart, church: buildChurch, cathedral: buildCathedral, civic: buildCivic, convent: buildConvent,
  quay: buildQuay, crane: buildCrane, shipyard: buildShipyard, cannon: buildCannon, cart: buildCart, crates: buildCrates, barrels: buildBarrels, anchor: buildAnchor, barricade: buildBarricade,
  stall: buildStall, sacks: buildSacks, fountain: buildFountain, lantern: buildLantern, column: buildColumn, well: buildWell, cross: buildCross, fence: buildFence, vats: buildVats, shed: buildShed, ruin: buildRuin, works: buildWorks, rubble: buildRubble, stack: buildStack, scaffold: buildScaffold };  // voxels.json kinds.rules -> 'shape'
function mover(kind, n0, p) {                                       // what was just built moves: its boxes leave the still city for the moving mesh
  const mine = boxes.splice(n0); if (!mine.length) return;
  movers.push([kind, dynBoxes.length, mine.length, hash(p.sprite + ':' + p.c + ',' + p.r) % 6283 / 1000, Math.max(...mine.map(b => b[4]))]);
  for (const b of mine) dynBoxes.push(b);
}
/* A front to another side (Daniel, 2026-12-23: the cabildo across the Plaza Mayor from the palace, and the casas
   principales round it, each facing the square). Every builder puts the front on +r, the camera's side. A placement
   with 'face' ('n': its front to -r, 'w' to -c, 'e' to +c) is built on a plot of the same centre, turned so that
   +r is that side (a quarter turn swaps its width and depth), and what it built is turned about that centre. Boxes
   stay boxes under a quarter or half turn; a lamp's wall turns with it. */
const TURNS = { n: [-1, 0, 0, -1], w: [0, -1, 1, 0], e: [0, 1, -1, 0] };   // (dx, dz) -> (a dx + b dz, c dx + d dz): +z goes to -z, -x, +x
const TURN_FACE = { n: { 0: 'z0', z0: 0, x0: 'x1', x1: 'x0' }, w: { 0: 'x0', z0: 'x1', x0: 'z0', x1: 0 }, e: { 0: 'x1', z0: 'x0', x0: 0, x1: 'z0' } };   // a lamp's wall (0 is +z, the front)
function turnedPlot(p, f) {
  if (f === 'n') return p;
  const cx = p.c + p.w / 2, cz = p.r + p.d / 2;
  return Object.assign({}, p, { c: cx - p.d / 2, r: cz - p.w / 2, w: p.d, d: p.w });
}
function turnBuilt(f, p, nb, nl) {
  const [a, b, c, d] = TURNS[f], cx = p.c + p.w / 2, cz = p.r + p.d / 2;
  const turn = (L) => {
    const x0 = L[0] - cx, z0 = L[2] - cz, x1 = L[3] - cx, z1 = L[5] - cz;
    const u0 = a * x0 + b * z0, v0 = c * x0 + d * z0, u1 = a * x1 + b * z1, v1 = c * x1 + d * z1;
    L[0] = cx + Math.min(u0, u1); L[3] = cx + Math.max(u0, u1); L[2] = cz + Math.min(v0, v1); L[5] = cz + Math.max(v0, v1);
  };
  for (let i = nb; i < boxes.length; i++) turn(boxes[i]);
  for (let i = nl; i < lamps.length; i++) { turn(lamps[i]); lamps[i][8] = TURN_FACE[f][lamps[i][8] || 0]; }
}
function buildPlacements() { const it = placementsMaker(); while (!it.next().done); }
function* placementsMaker() {                                        // yields between buildings, wherever its work has taken scale.redraw_ms
  const slice = VOX.scale.redraw_ms || 10; let tY = performance.now();
  if (!MAP.wall_runs || MAP.wall_runs.some(r => r && r.length)) for (const g of MAP.gates || []) { const x = g[0] * VS + 0.5, z = g[1] * VS + 0.5; lamp(x - 0.1, 1.3, z - 0.1, x + 0.1, 1.55, z + 0.1, (g[0] * 31 + g[1]) % 1000, true); }   // a torch at each gate, once the wall stands
  const PL = MAP.placements || [];
  plotOwn = new Int32Array(COLS * ROWS);                             // which building stands on each tile: a house stands farther in on a side it shares with another (plan B4)
  PL.forEach((q, i) => { const s = SPR[q.sprite]; if (!s || s.kind !== 'buildings') return; for (let r = q.r; r < q.r + (q.d || 1); r++) for (let c = q.c; c < q.c + (q.w || 1); c++) if (c >= 0 && r >= 0 && c < COLS && r < ROWS) plotOwn[r * COLS + c] = i + 1; });
  for (let i = 0; i < PL.length; i++) {
    if (performance.now() - tY > slice) { yield; tY = performance.now(); }
    const p0 = PL[i], sp = SPR[p0.sprite];
    if (!sp || sp.kind === 'people') continue;
    plotIdx = i + 1;
    const H = heightOf(p0, sp);
    // The 1586 layer: a building that is burnt, in ruins or going up is built as the burnt house, the ruin or the
    // works of its own family (the server's table, the one the isometric page's stage pictures come from), on its
    // own plot and at its own height. Before, only a sprite named so was; an ordinary house was built whole.
    const fam = p0.stage && (STAGES[p0.stage] || {})[p0.sprite], pf = fam ? Object.assign({}, p0, { sprite: fam, was: p0.sprite }) : p0;   // 'was': the building it is the ruin, the works or the burnt shell of
    const turn = TURNS[p0.face] && /buildings/.test(sp.kind || '') ? p0.face : null, p = turn ? turnedPlot(pf, turn) : pf;   // a front to another side than the camera's: built facing +r, then turned
    const nb0 = boxes.length, nl0 = lamps.length;
    const shape = SHAPES[ruleFor(p.sprite).shape];
    if (shape) {
      const nb = boxes.length;
      shape(p, H, ruleFor(p.sprite));
      if (!risingCut(p, nb)) {
        const NL = (VOX.weather || {}).night || {}, salt = hash(p.sprite + ':' + p.c + ',' + p.r) % 1000, cx = p.c + p.w / 2, z1 = p.r + p.d;
        if (!p.stage && new RegExp(NL.door_lights || '^(taberna|posada|meson|cabildo|aduana|hospital|convento|portales|bodega)').test(p.sprite)) lamp(cx - 0.08, 0.62, z1 - 0.02, cx + 0.08, 0.8, z1 + 0.1, salt, true);   // a lantern hung by the door
        else if (new RegExp(NL.torches || '^(muelle|garita)').test(p.sprite)) lamp(cx - 0.08, 0.5, z1 - 0.3, cx + 0.08, 0.68, z1 - 0.14, salt, true);   // a torch at the pier's end, at the sentry box
      }
    }
    else if (p.ship || sp.kind === 'ships') { const n0 = boxes.length; buildShip(p, H); mover('ship', n0, p); }
    else if (/objects/.test(sp.kind || '') && !/^(andamio|boqueron|galera|trinchera|escombros|solar|pozo_grande|catedral_obra|empalizada)/.test(p.sprite)) { if (p.sprite === 'ceiba' && p.centre) ceibaBed(p); const n0 = boxes.length; buildProp(p, sp, H); if (p.sprite === 'ceiba' || p.sprite === 'palma') mover('tree', n0, p); }
    else {
      const n0 = lamps.length, NL = (VOX.weather || {}).night || {}, h = hash(p.sprite + ':' + p.c + ',' + p.r), home = !p.stage || p.stage === 'descuidada';
      buildHouse(p, sp, ruleFor(p.sprite), H);
      const inn = home && new RegExp(NL.door_lights || '^(taberna|posada|meson|cabildo|aduana|hospital|convento|portales|bodega)').test(p.sprite);
      const lit = home && /^(lime|stone)$/.test(ruleFor(p.sprite).body || 'lime') && (h >>> 3) % 100 < (NL.lit_share == null ? 0.5 : NL.lit_share) * 100;
      if (inn || (lit && lamps.length === n0)) { const K0 = VOX.kit || {}, e = K0.inset == null ? 0.18 : K0.inset, cx = p.c + p.w / 2 + 0.3, z1 = p.r + p.d - e; lamp(cx - 0.07, 0.6, z1 + 0.02, cx + 0.07, 0.76, z1 + 0.14, h % 1000, true); }   // an inn keeps a lantern by its door; so does a house with someone home and no window on the street
    }
    if (turn) turnBuilt(turn, p0, nb0, nl0);
  }
}
/* The sun's place (docs/view/VISTA_PLAN.md, B7: long shadows at sunset). All day the sun stands where light.sun_dir puts it,
   the approved light; over the evening (light.sunset, from 'from' to 'to' of the turn's day) it sinks toward 'dir' and
   warms toward 'sun', and the city's shadow, drawn once for speed, is drawn again at each of 'steps' steps. k: 0 the
   day's sun, 1 the evening's. ?sun=x,y,z sets the day's. */
let sunDay = null, sunStep = -1;
function placeSun(k) {
  const span = Math.max(COLS, ROWS);
  if (!sunDay) { const sd = (Q.get('sun') || '').split(',').map(Number).filter(x => !isNaN(x)); sunDay = new THREE.Vector3(...(sd.length === 3 ? sd : VOX.light.sun_dir || [0.35, 0.9, 0.6])).normalize(); }
  const SS = (VOX.light || {}).sunset || {}, low = new THREE.Vector3(...(SS.dir || [-0.55, 0.3, 0.5])).normalize(), SD = sunDay.clone().lerp(low, k).normalize().multiplyScalar(span * 1.14);   // where the sun stands (light.sun_dir; ?sun=x,y,z to try another)
  sun.position.set(COLS / 2 + SD.x, SD.y, ROWS / 2 + SD.z);
  sun.target.position.set(COLS / 2, 0, ROWS / 2);
  sun.castShadow = SHADOW_MODE !== 'off';
  /* Crisp shadows (Daniel, 2026-12-16; the approved concept's are sharp, ours were a blur): the shadow's picture is
     spent on the built town alone, not on the whole map and its sea, and it is as large as the machine and the data
     allow. It is drawn once, so its size costs memory, not time. */
  const SH = VOX.light.shadows || {}, size = Math.min(parseInt(Q.get('smap') || '0') || SH.map || 4096, renderer.capabilities.maxTextureSize || 4096);
  if (shadowBase !== size) {                                       // a new size: every map kept for the distance (plan C3) goes
    for (const k in shadowMaps) if (shadowMaps[k] && shadowMaps[k] !== sun.shadow.map) shadowMaps[k].dispose();
    shadowMaps = {}; shadowGen = {}; shadowBase = size; shadowLevel = 0;
    if (sun.shadow.map) { sun.shadow.map.dispose(); sun.shadow.map = null; }
    sun.shadow.mapSize.set(size, size);
  }
  sun.shadow.radius = SH.radius == null ? 1 : SH.radius;
  const sc = sun.shadow.camera;
  let bx0 = Infinity, bx1 = -Infinity, bz0 = Infinity, bz1 = -Infinity;
  for (const p of MAP.placements || []) { if (!SPR[p.sprite] || SPR[p.sprite].kind === 'people') continue; bx0 = Math.min(bx0, p.c); bx1 = Math.max(bx1, p.c + p.w); bz0 = Math.min(bz0, p.r); bz1 = Math.max(bz1, p.r + p.d); }
  if (SH.fit === false || Q.get('sfit') === '0' || !(bx1 > bx0)) { sc.left = -span * 0.75; sc.right = span * 0.75; sc.top = span * 0.75; sc.bottom = -span * 0.75; sc.near = 1; sc.far = span * 3; shadowTexel = span * 1.5 / size; }
  else {
    const pad = SH.pad == null ? 8 : SH.pad, view = new THREE.Matrix4().lookAt(sun.position, sun.target.position, new THREE.Vector3(0, 1, 0)).setPosition(sun.position).invert(), q = new THREE.Vector3();
    let l = Infinity, r = -Infinity, b = Infinity, t = -Infinity, n = Infinity, f = -Infinity;
    for (const x of [bx0 - pad, bx1 + pad]) for (const z of [bz0 - pad, bz1 + pad]) for (const y of [-1, 16]) { q.set(x, y, z).applyMatrix4(view); l = Math.min(l, q.x); r = Math.max(r, q.x); b = Math.min(b, q.y); t = Math.max(t, q.y); n = Math.min(n, -q.z); f = Math.max(f, -q.z); }
    sc.left = l; sc.right = r; sc.bottom = b; sc.top = t; sc.near = Math.max(1, n - 5); sc.far = f + 5;
    shadowTexel = Math.max(r - l, t - b) / size;
    window.__shadow = { size, texel: [+( (r - l) / size).toFixed(3), +((t - b) / size).toFixed(3)] };   // tiles a texel, across and up (read by tests)
  }
  sc.updateProjectionMatrix();
  sun.shadow.bias = SH.bias == null ? -0.0004 : SH.bias; sun.shadow.normalBias = SH.normal_bias == null ? 0.03 : SH.normal_bias;
  renderer.shadowMap.needsUpdate = true;                           // with 'redraw: once', drawn when the map is built and at each step of the sunset
}
/* Plan C3: the shadow's map by the eye's distance. The 8192 map is for the near views (a texel a twentieth of a tile);
   from the whole city a pixel covers four to six of its texels, and the chip, reading five of them scattered for each
   pixel, spends half the frame on it. So up to two smaller maps are kept beside it (half and a quarter the size),
   and each frame the smallest is used whose texel is no wider than light.shadows.far_pixels (1.3) pixels at the
   middle of the screen, with a margin so the eye on the edge does not swap them back and forth. A map is drawn
   again only when it is used and the shadow changed since it was drawn (shadowGen). ?sfar=0: the one map. */
let shadowMaps = {}, shadowGen = {}, shadowBase = 0, shadowLevel = 0, shadowTexel = 0, shadowNow = 0;
function pickShadow() {
  if (!sun.castShadow || !shadowBase || !shadowTexel) return;
  const SH = VOX.light.shadows || {}, levels = Q.get('sfar') === '0' ? 1 : Math.max(1, SH.far_levels == null ? 3 : SH.far_levels), k = SH.far_pixels || 1.3;
  if (renderer.shadowMap.needsUpdate) shadowNow++;                 // the shadow changed: every map is old
  const px = camera.position.distanceTo(controls.target) * 2 * Math.tan(camera.fov * Math.PI / 360) / Math.max(1, renderer.domElement.height);
  let L = shadowLevel;
  while (L + 1 < levels && (shadowBase >> (L + 1)) >= 512 && shadowTexel * (1 << (L + 1)) <= k * px * 0.87) L++;   // farther: a smaller map
  while (L > 0 && shadowTexel * (1 << L) > k * px * 1.15) L--;     // nearer: a larger one
  if (L !== shadowLevel) {
    shadowMaps[shadowLevel] = sun.shadow.map;                      // kept, with the time it was drawn
    shadowLevel = L; const n = shadowBase >> L;
    sun.shadow.mapSize.set(n, n); sun.shadow.map = shadowMaps[L] || null;   // none yet: three makes it at this size
  }
  if (shadowGen[shadowLevel] !== shadowNow) { renderer.shadowMap.needsUpdate = true; shadowGen[shadowLevel] = shadowNow; }
  window.__shadowMap = { size: shadowBase >> shadowLevel, px: +px.toFixed(4), texel: +(shadowTexel * (1 << shadowLevel)).toFixed(4) };
}
/* Plan C2: fewer triangles in the buildings. They were whole boxes, twelve triangles each, every one drawn every
   frame wherever the eye was (one instanced mesh is one draw, never culled in parts). Now they are one mesh of faces:
   - a box's bottom on the ground goes, and so does a face that lies inside another box or against it;
   - the faces are sorted by the way they face, then by a square of the map (cityParts), and each frame only the
     squares in view are drawn, and of those only the ones whose faces can be turned toward the eye (a face toward +x
     is seen only from beyond it in x). When the sun's shadow is drawn, everything is.
   The boxes themselves stay as they were (the line of sight, the smoke, the probes read them). */
let cityParts = null, moverMat = null;
const CITY_CHUNK = 32, cityCol = new THREE.Color(), cityFrustum = new THREE.Frustum(), cityPV = new THREE.Matrix4();
function* cityFaces(list) {                                         // yields between which faces are kept and the writing of them, and wherever its work has taken scale.redraw_ms (plan C3: in two halves each held a frame 40 to 75 ms at every turn of the 1586 layer)
  const n = list.length, E = 1e-4, P = 0.002, X = new Float64Array(n * 6), NT = COLS * ROWS;
  const slice = VOX.scale.redraw_ms || 10; let tY = performance.now(); const due = () => performance.now() - tY > slice;
  for (let i = 0; i < n; i++) { const b = list[i], o = i * 6; X[o] = b[0]; X[o + 1] = b[1]; X[o + 2] = b[2]; X[o + 3] = b[3]; X[o + 4] = b[4]; X[o + 5] = b[5]; }
  // which boxes stand over each tile (a start and a count in one list), for the test of a face against its neighbours
  const R4 = new Int32Array(n * 4), cnt = new Int32Array(NT + 1);
  for (let i = 0; i < n; i++) {
    const o = i * 6, c0 = Math.max(0, Math.floor(X[o])), c1 = Math.min(COLS - 1, Math.floor(X[o + 3] - E)), r0 = Math.max(0, Math.floor(X[o + 2])), r1 = Math.min(ROWS - 1, Math.floor(X[o + 5] - E));
    R4[i * 4] = c0; R4[i * 4 + 1] = c1; R4[i * 4 + 2] = r0; R4[i * 4 + 3] = r1;
    for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) cnt[r * COLS + c + 1]++;
  }
  for (let k = 0; k < NT; k++) cnt[k + 1] += cnt[k];
  const fill = cnt.slice(0, NT), ids = new Int32Array(cnt[NT]);
  for (let i = 0; i < n; i++) for (let r = R4[i * 4 + 2]; r <= R4[i * 4 + 3]; r++) for (let c = R4[i * 4]; c <= R4[i * 4 + 1]; c++) ids[fill[r * COLS + c]++] = i;
  if (due()) { yield; tY = performance.now(); }
  const CW = Math.ceil(COLS / CITY_CHUNK), CH = Math.ceil(ROWS / CITY_CHUNK), NC = CW * CH;
  const faces = new Int32Array(n * 6), key = new Int32Array(n * 6), bucket = new Int32Array(6 * NC + 1), hidden = new Int32Array(n * 6);
  let m = 0, h = 0;
  for (let i = 0; i < n; i++) {
    if ((i & 511) === 511 && due()) { yield; tY = performance.now(); }
    const o = i * 6, mx = (X[o] + X[o + 3]) / 2, my = (X[o + 1] + X[o + 4]) / 2, mz = (X[o + 2] + X[o + 5]) / 2;
    const ch = Math.min(CW - 1, Math.max(0, Math.floor(mx / CITY_CHUNK))) + Math.min(CH - 1, Math.max(0, Math.floor(mz / CITY_CHUNK))) * CW;
    for (let a = 0; a < 3; a++) for (let s = 0; s < 2; s++) {
      if (a === 1 && !s && X[o + 1] <= 1e-3) { hidden[h++] = o + a * 2 + s; continue; }   // a bottom on the ground
      // covered: a point just outside the face, at its middle, lies in another box that spans the whole face
      const qa = (s ? X[o + a + 3] + P : X[o + a] - P), qx = a === 0 ? qa : mx, qz = a === 2 ? qa : mz;
      let hid = false;
      if (qx >= 0 && qz >= 0 && qx < COLS && qz < ROWS) {
        const k = (qz | 0) * COLS + (qx | 0);
        for (let t = cnt[k], e = cnt[k + 1]; t < e && !hid; t++) {
          const j = ids[t]; if (j === i) continue;
          const p = j * 6;
          if (!(X[p + a] < qa && X[p + a + 3] > qa)) continue;
          let all = true;
          for (let b2 = 0; b2 < 3; b2++) if (b2 !== a && (X[p + b2] > X[o + b2] + E || X[p + b2 + 3] < X[o + b2 + 3] - E)) { all = false; break; }
          hid = all;
        }
      }
      if (hid) { hidden[h++] = o + a * 2 + s; continue; }
      const d = a * 2 + (s ? 0 : 1);                                   // 0 +x, 1 -x, 2 +y, 3 -y, 4 +z, 5 -z
      faces[m] = o + a * 2 + s; key[m] = d * NC + ch; bucket[key[m] + 1]++; m++;
    }
  }
  for (let k = 0; k < 6 * NC; k++) bucket[k + 1] += bucket[k];
  const at = bucket.slice(0, 6 * NC), order = new Int32Array(m + h);
  for (let t = 0; t < m; t++) order[at[key[t]]++] = faces[t];
  order.set(hidden.subarray(0, h), m);                               // the faces no eye sees go last: drawn only when the shadow is, so it falls as it did from whole boxes (without them, light came through where a box met another)
  yield; tY = performance.now();
  // each box's colour once (its jitter on its own colour), as the instanced boxes had it
  const shade = new Uint16Array(n * 3), shades = new Map(), grains = new Uint8Array(n);
  for (let i = 0; i < n; i++) {
    const b = list[i], ck = b[7] ? b[6] + ':' + b[7] : b[6]; let sh = shades.get(ck);
    if (!sh) { cityCol.set(b[6]); if (b[7]) cityCol.offsetHSL(0, 0, b[7]); sh = [Math.round(cityCol.r * 65535), Math.round(cityCol.g * 65535), Math.round(cityCol.b * 65535)]; shades.set(ck, sh); }
    shade[i * 3] = sh[0]; shade[i * 3 + 1] = sh[1]; shade[i * 3 + 2] = sh[2]; grains[i] = grainOf(b[6]);
  }
  const M = m + h, S = cityBuffers(M), pos = S.pos, nor = S.nor, rgb = S.rgb, grn = S.grn, idx = S.idx, cv = new Float64Array(3);
  const US = [[0, 0, 1, 1], [0, 1, 1, 0]], WS = [[0, 1, 1, 0], [0, 0, 1, 1]];   // the corners on the face's two other axes, anticlockwise seen from outside (low side, high side)
  const put = t => {                                                  // the face order[t] into the buffers, at place t
    const f = order[t], o = f - (f % 6), i = o / 6, a = ((f % 6) / 2) | 0, s = f % 2, v = s ? X[o + a + 3] : X[o + a], u = (a + 1) % 3, w = (a + 2) % 3;
    const us = US[s], ws = WS[s], p = t * 12, nv = s ? 127 : -127, r = shade[i * 3], g = shade[i * 3 + 1], bl = shade[i * 3 + 2];
    cv[a] = v;
    for (let j = 0; j < 4; j++) {
      cv[u] = us[j] ? X[o + u + 3] : X[o + u]; cv[w] = ws[j] ? X[o + w + 3] : X[o + w];
      const q = p + j * 3;
      pos[q] = cv[0]; pos[q + 1] = cv[1]; pos[q + 2] = cv[2];
      nor[q] = nor[q + 1] = nor[q + 2] = 0; nor[q + a] = nv; rgb[q] = r; rgb[q + 1] = g; rgb[q + 2] = bl; grn[t * 4 + j] = grains[i];   // the buffers are used again: a normal's other two cleared
    }
    const vi = t * 4, ii = t * 6; idx[ii] = vi; idx[ii + 1] = vi + 1; idx[ii + 2] = vi + 2; idx[ii + 3] = vi; idx[ii + 4] = vi + 2; idx[ii + 5] = vi + 3;
  };
  const parts = [];
  for (let k = 0; k < 6 * NC; k++) {
    const s0 = bucket[k], s1 = bucket[k + 1]; if (s1 === s0) continue;
    const d = (k / NC) | 0, ax = d >> 1;
    let lo = Infinity, hi = -Infinity, x0 = Infinity, y0 = Infinity, z0 = Infinity, x1 = -Infinity, y1 = -Infinity, z1 = -Infinity;
    for (let t = s0; t < s1; t++) {
      if ((t & 2047) === 2047 && due()) { yield; tY = performance.now(); }
      const f = order[t], o = f - (f % 6), a = ((f % 6) / 2) | 0, v = f % 2 ? X[o + a + 3] : X[o + a];
      if (v < lo) lo = v; if (v > hi) hi = v;
      if (X[o] < x0) x0 = X[o]; if (X[o + 1] < y0) y0 = X[o + 1]; if (X[o + 2] < z0) z0 = X[o + 2];
      if (X[o + 3] > x1) x1 = X[o + 3]; if (X[o + 4] > y1) y1 = X[o + 4]; if (X[o + 5] > z1) z1 = X[o + 5];
      put(t);
    }
    parts.push({ d, ax, plus: !(d & 1), lo, hi, box: new THREE.Box3(new THREE.Vector3(x0, y0, z0), new THREE.Vector3(x1, y1, z1)), start: s0 * 6, count: (s1 - s0) * 6 });
  }
  for (let t = m; t < M; t++) { if ((t & 2047) === 2047 && due()) { yield; tY = performance.now(); } put(t); }
  const g = S.g;
  let bx0 = Infinity, by0 = Infinity, bz0 = Infinity, bx1 = -Infinity, by1 = -Infinity, bz1 = -Infinity;   // the bounds, given: three would measure them over the whole buffer, old faces past M included
  for (let o = 0; o < n * 6; o += 6) { if (X[o] < bx0) bx0 = X[o]; if (X[o + 1] < by0) by0 = X[o + 1]; if (X[o + 2] < bz0) bz0 = X[o + 2]; if (X[o + 3] > bx1) bx1 = X[o + 3]; if (X[o + 4] > by1) by1 = X[o + 4]; if (X[o + 5] > bz1) bz1 = X[o + 5]; }
  g.boundingBox = n ? new THREE.Box3(new THREE.Vector3(bx0, by0, bz0), new THREE.Vector3(bx1, by1, bz1)) : new THREE.Box3(new THREE.Vector3(), new THREE.Vector3());
  g.boundingSphere = g.boundingBox.getBoundingSphere(new THREE.Sphere());
  S.faces = M; S.sent = false;
  return { g, slot: S, parts: { list: parts, total: m * 6, shadow: M * 6, all: Q.get('cull') === '0' } };   // ?cull=0: every kept face every frame, whichever way it faces (the faces dropped as hidden stay dropped)
}
/* Plan C3, the frame after a redraw: the new faces went to the graphics chip all at once in the first frame that drew
   them, about 17 MB on the 1586 start, 12 to 83 ms of that frame. Now the city has two sets of buffers: the one
   drawn, and the other, which a redraw fills and sends over a few frames, scale.upload_mb at a time (cityUpload),
   before the two change places in one frame. A set is made a fifth larger than it needs, so the growing town seldom
   outgrows it; a new set goes over whole, once. */
const citySets = [null, null]; let citySet = 0;                      // citySet: the one drawn
function citySetMake(k, M) {
  const cap = Math.ceil(M * 1.2) + 256, g = new THREE.BufferGeometry();
  const S = { k, cap, g, fresh: true, faces: 0, sent: false, pos: new Float32Array(cap * 12), nor: new Int8Array(cap * 12), rgb: new Uint16Array(cap * 12), grn: new Uint8Array(cap * 4), idx: new Uint32Array(cap * 6) };
  g.setAttribute('position', new THREE.BufferAttribute(S.pos, 3));
  g.setAttribute('normal', new THREE.BufferAttribute(S.nor, 3, true));
  g.setAttribute('color', new THREE.BufferAttribute(S.rgb, 3, true));
  g.setAttribute('grain', new THREE.BufferAttribute(S.grn, 1, true));
  g.setIndex(new THREE.BufferAttribute(S.idx, 1));
  if (citySets[k]) citySets[k].g.dispose();                          // the old set was not the one drawn
  citySets[k] = S; return S;
}
function cityBuffers(M) {                                            // the set a redraw writes into: the one not drawn, big enough for M faces
  const k = cityMesh ? 1 - citySet : citySet, S = citySets[k];
  return S && S.cap >= M ? S : citySetMake(k, M);
}
let warmScene = null, warmMesh = null, warmTarget = null;
function warmSend(g) {                                               // what has changed in g's buffers, sent to the chip now: a draw of it into one pixel, with no light
  if (!warmScene) {
    warmScene = new THREE.Scene(); warmTarget = new THREE.WebGLRenderTarget(1, 1);
    warmMesh = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ colorWrite: false, depthWrite: false })); warmMesh.frustumCulled = false; warmScene.add(warmMesh);
  }
  warmMesh.geometry = g;
  const was = renderer.getRenderTarget(); renderer.setRenderTarget(warmTarget); renderer.render(warmScene, camera); renderer.setRenderTarget(was);
}
function cityMark(S, budget) {                                       // mark the next parts of the set's faces to send, up to budget bytes; false when all are marked
  const M = S.faces, A = S.g.attributes, list = [[A.position, M * 12], [A.normal, M * 12], [A.color, M * 12], [A.grain, M * 4], [S.g.index, M * 6]];
  if (!S.mark) S.mark = [0, 0];                                      // [which attribute, how far]
  let room = budget;
  while (S.mark[0] < list.length && room > 0) {
    const [a, n] = list[S.mark[0]], per = a.array.BYTES_PER_ELEMENT, s = S.mark[1], take = Math.min(n - s, Math.max(1, Math.floor(room / per)));
    if (take > 0) { a.addUpdateRange(s, take); a.needsUpdate = true; room -= take * per; }
    if (s + take >= n) { S.mark[0]++; S.mark[1] = 0; } else S.mark[1] = s + take;
  }
  return S.mark[0] < list.length;
}
function* cityUpload(S) {                                            // the set's faces to the chip, a part a frame
  if (S.fresh) { warmSend(S.g); S.fresh = false; S.sent = true; return; }   // a new set goes whole (three sends a new buffer whole)
  const budget = (VOX.scale.upload_mb || 4) * 1048576; S.mark = null;
  for (;;) { const more = cityMark(S, budget); warmSend(S.g); if (!more) break; yield; }
  S.sent = true; S.mark = null;
}
function cityGroups() {                                              // before each frame: the parts of the city to draw
  if (!cityMesh || !cityParts) return;
  const g = cityMesh.geometry; g.clearGroups();
  if (renderer.shadowMap.needsUpdate || renderer.shadowMap.autoUpdate) { g.addGroup(0, cityParts.shadow, 0); return; }   // the shadow is drawn from the sun: all of it, the hidden faces too
  if (cityParts.all) { g.addGroup(0, cityParts.total, 0); return; }
  camera.updateMatrixWorld();
  cityFrustum.setFromProjectionMatrix(cityPV.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
  const e = [camera.position.x, camera.position.y, camera.position.z];
  let s = -1, end = -1, drawn = 0;
  for (const p of cityParts.list) {
    if (p.plus ? e[p.ax] <= p.lo : e[p.ax] >= p.hi) continue;        // every face of it turned away from the eye
    if (!cityFrustum.intersectsBox(p.box)) continue;
    drawn += p.count;
    if (p.start === end) end += p.count; else { if (s >= 0) g.addGroup(s, end - s, 0); s = p.start; end = p.start + p.count; }
  }
  if (s >= 0) g.addGroup(s, end - s, 0);
  cityParts.drawn = drawn;
}
/* A redraw of the map in steps, so no one frame waits for all of it (the 1586 layer redraws at every turn; plan C2):
   the placements and the moving boxes; the faces, cut by time; their sending to the chip, in parts (cityUpload); the
   line-of-sight grid, cut by time; the dark corners' map, drawn and then sent; then the new faces take the old ones'
   place in one frame. Until then the old mesh is drawn. */
function cityStart(groundDone) { const it = cityStartMaker(groundDone); while (!it.next().done); }
let placing = false, boxesGen = 0, moverSrc = null;                                   // placing: the city's boxes are being made again, over frames, and are not whole; boxesGen: counted up each time they are whole again
function* cityStartMaker(groundDone) {                               // yields between buildings wherever its work has taken scale.redraw_ms (plan C3: 25 to 45 ms in one frame at every 1586 turn). Meanwhile the moving boxes and the lamps hold still and nothing new is placed from the boxes
  placing = true;
  boxes.length = 0; lamps.length = 0; lampsDirty = true; dynBoxes.length = 0; movers.length = 0;
  const tb0 = performance.now(); let tp = 0;
  if (!groundDone) buildGround();
  const tb1 = performance.now();
  { const it = placementsMaker(); let t = performance.now(); while (!it.next().done) { tp += performance.now() - t; yield; t = performance.now(); } tp += performance.now() - t; }
  if (ROOM_Q && ROOM) buildRoom();                                  // the inside of a building (plan D)
  placing = false; lampsDirty = true; boxesGen++;
  const tb2 = performance.now(), col = new THREE.Color();
  if (moverMesh) { scene.remove(moverMesh); moverMesh.geometry.dispose(); }
  if (!moverMat) moverMat = clouded(new THREE.MeshLambertMaterial({ vertexColors: false }));
  moverMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), moverMat, Math.max(1, dynBoxes.length));
  dynBoxes.forEach((b, i) => { col.set(b[6]); if (b[7]) col.offsetHSL(0, 0, b[7]); moverMesh.setColorAt(i, col); });
  moverMesh.count = dynBoxes.length; moverMesh.castShadow = true; moverMesh.receiveShadow = true; moverMesh.frustumCulled = false;
  moverSrc = { dyn: dynBoxes.slice(), mov: movers.slice() };
  scene.add(moverMesh); updateMovers(0, true);
  window.__rebuild = Object.assign(window.__rebuild || {}, { ground: groundDone ? (window.__rebuild || {}).ground : Math.round(tb1 - tb0), places: Math.round(tp), movers: Math.round(performance.now() - tb2), boxes: boxes.length });
}
function cityFinish(made, facesMs, pre) {                            // pre: the corner map and the sight grid, made in steps of their own before (buildCitySpread)
  const tm = performance.now(), geom = made.g, S = made.slot;
  if (!S.sent) { if (!S.fresh) { S.mark = null; cityMark(S, Infinity); S.mark = null; } S.sent = true; }   // made all at once: sent with the first frame that draws it
  cityParts = made.parts;                                            // with the mesh they belong to, in the same frame
  citySet = S.k;
  if (cityMesh) cityMesh.geometry = geom;                            // the material stays (a new one was a new program to compile at every redraw: the 1586 layer's hitch); the set it leaves is the next redraw's
  else {
    const mat = grained(cornered(wetted(clouded(new THREE.MeshLambertMaterial({ vertexColors: true })), (((VOX.weather || {}).wet || {}).roof) ?? 0.3), 'wall'));
    mat.customProgramCacheKey = () => 'c16-city' + (grainAmount() ? '-grain' : '');                    // its own program: three keys a program by the outermost piece of shader
    cityMesh = new THREE.Mesh(geom, [mat]);                          // a list of one material, so the mesh is drawn by its groups: the parts in view (cityGroups)
    cityMesh.castShadow = true; cityMesh.receiveShadow = true;
    scene.add(cityMesh);
    if (!SHOT && !SHEET) { const O = citySetMake(1 - S.k, Math.round(S.cap / 1.2)); warmSend(O.g); O.fresh = false; }   // the other set now, while the town is first drawn, so no later redraw sends a new one whole
  }
  S.fresh = false;
  buildWallLine();
  if (pre) cornerUse(pre.corner); else buildCornerMap();
  const ts = performance.now(); if (!pre) buildSight(); const sight = pre ? pre.sight : Math.round(performance.now() - ts);   // the line-of-sight grid: what it adds to a redraw, in ms
  if (!ROOM_Q && !scene.getObjectByName('sea')) {                               // the sea beyond the map, a block under the street
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), seaed(clouded(new THREE.MeshLambertMaterial({ color: (VOX.ground['0'] || ['#2f7fa8'])[0] })), true));
    sea.name = 'sea'; sea.rotation.x = -Math.PI / 2; sea.position.set(COLS / 2, -B - 0.01, ROWS / 2); sea.receiveShadow = true;
    scene.add(sea);
  }
  sunDay = null; sunStep = -1; placeSun(0);                         // the sun of the day, and its shadow
  window.__rebuild = Object.assign(window.__rebuild || {}, { faces: facesMs, city_faces: cityParts.total / 6, sight, mesh: Math.round(performance.now() - tm) });   // what a redraw of the map costs, in ms (read by probes)
}
function buildCity(groundDone) {                                     // all at once (the contact sheet, a first picture)
  cityStart(groundDone);
  const t = performance.now(), it = cityFaces(boxes); let r; while (!(r = it.next()).done);
  cityFinish(r.value, Math.round(performance.now() - t));
}
async function buildCitySpread(frame) {                              // a step a frame (a redraw while the page runs)
  { const it = cityStartMaker(true); while (!it.next().done) await frame(); }   // the buildings' boxes, cut by time
  await frame();
  const it = cityFaces(boxes); let r, ms = 0;
  for (;;) { const t = performance.now(); r = it.next(); ms += performance.now() - t; if (r.done) break; await frame(); }
  await frame();
  const up = cityUpload(r.value.slot); let sends = 0;                // the faces to the chip, a part a frame (plan C3)
  for (;;) { sends++; if (up.next().done) break; await frame(); }
  await frame();
  const sm = sightMaker(); let sight = 0;                            // the line-of-sight grid, cut by time
  for (;;) { const t = performance.now(), d = sm.next().done; sight += performance.now() - t; if (d) break; await frame(); }
  sight = Math.round(sight);
  await frame();
  const corner = cornerMake();                                       // the corner map drawn, then sent, each in a frame of its own
  if (corner) { await frame(); renderer.initTexture(corner); }
  await frame();
  cityFinish(r.value, Math.round(ms), { corner, sight });
  window.__rebuild.sends = sends;
}

/* ---------------------------------------------------------------- box people (ruling V18) */
/* A person is a small tree of joints, kept out of the scene; the boxes hanging from it are all drawn as one instanced
   mesh, one draw call for everybody (plan section 13: one mesh a box was about 900 draw calls with the city in view). */
let partsOut = null, peopleMesh = null, peopleDirty = true;
const pMat = new THREE.Matrix4(), pCol = new THREE.Color(), ZERO4 = new THREE.Matrix4().makeScale(0, 0, 0);
/* A figure out of the eye's view, or in, is drawn at no size and its joints are not worked out (they were, for every
   person and animal every frame: 16% of the page's time). The eye's view is the one the frame is drawn with; a
   figure's reach is a bound, whatever its joints' turns. Only when the shadow is drawn once: in 'frame' mode a figure
   out of view can throw its shadow into it. */
const figView = new THREE.Frustum(), figPV = new THREE.Matrix4(), figS = new THREE.Sphere();
let figCull = false;
function figViewSet() {
  figCull = SHADOW_ONCE && Q.get('cullfig') !== '0';               // ?cullfig=0: every figure worked out, as before
  if (!figCull) return;
  camera.updateMatrixWorld();
  figView.setFromProjectionMatrix(figPV.multiplyMatrices(camera.projectionMatrix, camera.matrixWorldInverse));
}
function reach(o) {                                                  // how far any box under o reaches from o's origin, in its parent's units (a scale under 1, as a paper put away, counted as 1)
  let r = o.userData && o.userData.size ? o.userData.size.length() : 0;
  for (const c of o.children) r = Math.max(r, c.position.length() + reach(c));
  return r * Math.max(1, o.scale.x, o.scale.y, o.scale.z);
}
function figSeen(g) {
  if (!figCull) return true;
  let r = g.userData.reach;
  if (r == null) { r = 0; for (const c of g.children) r = Math.max(r, c.position.length() + reach(c)); g.userData.reach = r = r * 1.25 + 0.25; }   // with room to spare (the cloth seller's rod slides)
  figS.center.copy(g.position); figS.radius = r * Math.max(g.scale.x, g.scale.y, g.scale.z);
  return figView.intersectsSphere(figS);
}
function part(w, h, d, c, y) {
  const o = new THREE.Object3D(); o.position.y = y; o.userData = { size: new THREE.Vector3(w, h, d), colour: c };
  partsOut.push(o); return o;
}
function updatePeople() {
  if (peopleDirty) {                                               // somebody new: count the boxes and colour them
    let n = 0; for (const a of actors.values()) n += a.g.userData.parts.length;
    if (!peopleMesh || peopleMesh.instanceMatrix.count < n) {
      if (peopleMesh) { scene.remove(peopleMesh); peopleMesh.geometry.dispose(); peopleMesh.material.dispose(); }
      const g = new THREE.BoxGeometry(1, 1, 1); g.translate(0, -0.5, 0);   // a box hangs from its top, as a limb from its joint
      peopleMesh = new THREE.InstancedMesh(g, clouded(new THREE.MeshLambertMaterial()), Math.max(1024, n * 2));
      peopleMesh.frustumCulled = false; peopleMesh.castShadow = !SHADOW_ONCE;
      scene.add(peopleMesh); peopleNew = true;
    }
    const BK = (VOX.people || {}).bankrupt || {}, bkTo = new THREE.Color(BK.toward || '#c9c3b6'), bkK = BK.share == null ? 0.55 : BK.share;   // a bankrupt house's people washed out, as the isometric page draws them faded
    let i = 0; for (const a of actors.values()) for (const p of a.g.userData.parts) { pCol.set(p.userData.colour); if (a.bankrupt) pCol.lerp(bkTo, bkK); peopleMesh.setColorAt(i++, pCol); }
    peopleMesh.count = n; if (peopleMesh.instanceColor) peopleMesh.instanceColor.needsUpdate = true;
    peopleDirty = false;
  }
  let i = 0; const goIn = (((VOX.weather || {}).rain || {}).go_in || 0) * RAIN, all = peopleNew; peopleNew = false;
  for (const a of actors.values()) {
    const inside = a.in = !a.house && (a.home3 || (a.salt % 100) / 100 < goIn);   // in a squall most of the townsfolk go in (the 2D view's rule); heads of house keep to their errands
    const G = a.g, parts = G.userData.parts, none = inside || !figSeen(G), at = a.at; a.at = i;
    const still = !none && figStill(G), same = !all && at === i && a.was === G && a.drawn === !none && (none || still);   // as in its last frame drawn: its boxes stand (C3: two in three of the figures in view, in a frame)
    a.was = G; a.drawn = !none;
    if (same) { i += parts.length; continue; }
    if (none) { for (let k = 0; k < parts.length; k++) peopleMesh.setMatrixAt(i++, ZERO4); continue; }
    G.updateMatrixWorld(true);
    for (const p of parts) { pMat.copy(p.matrixWorld).scale(p.userData.size); peopleMesh.setMatrixAt(i++, pMat); }
  }
  peopleMesh.instanceMatrix.needsUpdate = true;
}
let peopleNew = false;
function figStill(G) {                                               // every joint and prop of the figure where it was when last asked (and the answer kept for the next asking)
  const U = G.userData;
  if (!U.nodes) { U.nodes = []; G.traverse(o => U.nodes.push(o)); U.was = new Float64Array(U.nodes.length * 10).fill(NaN); }
  const N = U.nodes, W = U.was; let still = true;
  for (let k = 0, q = 0; k < N.length; k++, q += 10) {
    const o = N[k], P = o.position, R = o.quaternion, S = o.scale;
    if (W[q] !== P.x || W[q + 1] !== P.y || W[q + 2] !== P.z || W[q + 3] !== R.x || W[q + 4] !== R.y || W[q + 5] !== R.z || W[q + 6] !== R.w || W[q + 7] !== S.x || W[q + 8] !== S.y || W[q + 9] !== S.z) {
      still = false; W[q] = P.x; W[q + 1] = P.y; W[q + 2] = P.z; W[q + 3] = R.x; W[q + 4] = R.y; W[q + 5] = R.z; W[q + 6] = R.w; W[q + 7] = S.x; W[q + 8] = S.y; W[q + 9] = S.z;
    }
  }
  return still;
}

function makePerson(kind, name, head, face) {                       // face: whose face, when the clothes are a stand-in's (a notable's own kind)
  const P = VOX.people, cols = P[kind] || P.default, skin = P.skin[hash(name) % P.skin.length];
  if (!Array.isArray(cols)) {                                        // a look of its own (voxels.json, people.<kind>): María's, or one from the approved line-up
    const L = cols.like ? Object.assign({}, P[cols.like], cols, { like: undefined }) : cols;   // 'like': another kind's look with only what it names changed (the stallkeepers in the women's colours)
    return L.dress ? makeSeller(L, face || kind) : makeFigure(L, name, head, face || kind);
  }
  const h = VOX.scale.person_height, g = new THREE.Group(), parts = partsOut = [];
  const legH = 0.40 * h, bodyH = 0.36 * h, headH = 0.20 * h;
  // pivots: a limb hangs from its joint, so a swing turns it about the hip or the shoulder
  const hipL = new THREE.Group(), hipR = new THREE.Group(), shL = new THREE.Group(), shR = new THREE.Group();
  hipL.position.set(-0.075 * h, legH, 0); hipR.position.set(0.075 * h, legH, 0);
  hipL.add(part(0.12 * h, legH, 0.13 * h, cols[1], 0)); hipR.add(part(0.12 * h, legH, 0.13 * h, cols[1], 0));
  const top = legH + bodyH;
  shL.position.set(-0.2 * h, top - 0.02 * h, 0); shR.position.set(0.2 * h, top - 0.02 * h, 0);
  shL.add(part(0.1 * h, 0.34 * h, 0.11 * h, cols[0], 0)); shR.add(part(0.1 * h, 0.34 * h, 0.11 * h, cols[0], 0));
  g.add(hipL, hipR, shL, shR, part(0.3 * h, bodyH, 0.17 * h, cols[0], top));
  g.add(part(0.2 * h, headH, 0.19 * h, skin, top + headH));
  addFace(g, h, top + headH, skin, P.hair[hash(name + 'h') % P.hair.length], face || 'default', name);
  if (cols[2]) { g.add(part(0.34 * h, 0.03 * h, 0.32 * h, cols[2], top + headH + 0.03 * h)); g.add(part(0.2 * h, 0.08 * h, 0.19 * h, cols[2], top + headH + 0.11 * h)); }
  g.userData = { hipL, hipR, shL, shR, parts, top: top + headH + 0.12 * h };
  return g;
}

/* The people from the approved line-up (plan B1; studio/voxels.json, concept_people, approved 2026-12-18 with studio
   QA's notes): each kind's outline and its two or three main colours, the rest left plain. A look is data
   (people.<kind> as an object, its keys in people.about): what is worn on the body, the arms and the legs, a coat or
   a cloak, an apron, a ruff, a chain, a hat of one of a few shapes, and what is carried. Skin is drawn from
   people.skin by the name's hash for every kind (QA's note 4), within 'skin_range' where the look gives one. */
/* A named head's accent (Daniel, 2026-12-21: heads of one kind told apart): one colour from people.accent.palette and
   one place, a broad hat band or a sash at the waist, both picked by the name's hash, so the 23 merchant houses are 23
   men, not one. Only heads (the cast's houses, the notables), never the crowd; a look with accent: false has none. */
function accentOf(L, name) {
  const A = (VOX.people || {}).accent;
  if (!A || L.accent === false || !(A.palette || []).length) return null;
  let k = hash(name + '·accent'); k = Math.imul(k ^ (k >>> 16), 0x45d9f3b) >>> 0; k = (k ^ (k >>> 16)) >>> 0;   // mixed: the raw hash's low bits followed the name too closely (studio QA 2026-12-21: green on 19 of 66)
  const places = A.where || ['band', 'sash', 'both'], H = L.hat || {};
  const hatBand = ['wide', 'plumed', 'capotain', 'straw', 'slouch'].includes(H.type), covered = !!(L.cloak || L.coat);
  let at = places[(k >>> 11) % places.length];
  if (!hatBand) at = 'sash'; else if (covered) at = 'band';          // no brim to band: a sash; a coat or cloak over the waist: the band
  const rgb = c => [1, 3, 5].map(i => parseInt(c.slice(i, i + 2), 16)), far = (a, b) => !b || Math.hypot(...rgb(a).map((v, i) => v - rgb(b)[i])) >= (A.min_distance ?? 60);
  const under = [...(at !== 'band' ? [L.bare_chest ? null : L.body, L.belt] : []), ...(at !== 'sash' ? [H.col, H.band] : [])];   // never a colour too near what it sits on, or the kind's own band (both places when it is worn as both)
  let col = A.palette[k % A.palette.length];
  for (let n = 0; n < A.palette.length && !under.every(u => far(col, u)); n++) col = A.palette[(k + n + 1) % A.palette.length];
  return { col, band: at !== 'sash', sash: at !== 'band', deep: L.apron ? (A.sash_depth_apron ?? 0.22) : 0.19 };
}
/* Faces (studio/voxels.json, people.face; Daniel, 2026-12-22: "but people dont have faces yet"), from the approved
   line-up: two eyes, brows in the hair's colour, a nose that stands out (it also tells front from back), a mouth, and
   a beard by kind, picked by the name's hash so two men of one kind differ. Thin blocks on the front of the head (a
   box person faces +z), in the people's one instanced mesh. A feature stands a little out of the face so it never
   flickers against it; the mouth stands out of a beard. The kind is the face's own: a notable who wears a stand-in's
   clothes keeps her own face (studio QA, 2026-12-22: Doña Dhyna Luna, dressed as a vecino, had his goatee). A mouth
   or a brow too close to the skin's own shade to be seen takes the dark one (the mouth vanished on the darkest skin).
   Over a ruff the chin's beard stands out in front of it, as the pointed beards of the day lay on the ruff. */
function lumOf(col) { const n = parseInt(String(col).slice(1), 16), lin = v => (v /= 255) <= 0.04045 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; return 0.2126 * lin(n >> 16) + 0.7152 * lin(n >> 8 & 255) + 0.0722 * lin(n & 255); }
function contrastOf(a, b) { const x = lumOf(a), y = lumOf(b); return (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05); }
function addFace(g, h, crown, skin, hair, kind, name, ruff) {
  const F = (VOX.people || {}).face;
  if (!F || Q.get('faces') === '0') return;                          // ?faces=0: plain heads, to measure what the faces cost
  const front = 0.095, T = F.depth, B = F.beard_depth, S = F.shapes; // the head's front face (half its 0.19 depth); a feature's depth, a beard's
  const seen = (col, dark) => { for (const k of [1, 0.75, 0.5, 0.25]) { const c = '#' + new THREE.Color(col).multiplyScalar(k).getHexString(); if (contrastOf(c, skin) >= F.min_contrast) return c; } return dark; };   // its own colour, else the first darker shade of it that shows (its light scaled, so a red beard goes red-brown, not brown)
  const brow = seen(hair, F.dark_hair), mouth = seen(F.mouth, F.dark_mouth);
  const bit = (w, ht, col, y, x = 0, d = T, out = 0) => { const o = part(w * h, ht * h, d * h, col, crown - y * h); o.position.x = x * h; o.position.z = (front + d / 2 - 0.004 + out) * h; g.add(o); };
  const box = ([w, ht, y, x = 0], col, d, out) => bit(w, ht, col, y, x, d, out);
  for (const sx of [-1, 1]) {
    bit(F.eye_w, F.eye_h, F.eye, F.eye_y, sx * F.eye_x);
    bit(F.brow_w, F.brow_h, brow, F.eye_y - F.brow_gap - F.brow_h, sx * F.eye_x);
  }
  bit(F.nose_w, F.nose_h, darker(skin, F.nose_shade ?? 0.12), F.nose_y, 0, F.nose_d);
  const list = (F.beards || {})[kind], beard = list && list.length ? list[hash(name + '·beard') % list.length] : null;
  if (beard === 'full') {
    box(S.full, brow, B);                                            // the beard over the jaw, and down the cheeks to the ears
    const [w, ht, d, y, x, z] = S.sideburn;
    for (const sx of [-1, 1]) { const o = part(w * h, ht * h, d * h, brow, crown - y * h); o.position.x = sx * x * h; o.position.z = z * h; g.add(o); }
  }
  if (beard) box(S.moustache, brow, B);                              // under the nose, whole: a nose that split it made two more eyes (studio QA)
  if (beard === 'goatee' || (beard === 'full' && ruff)) box(S.goatee, brow, ruff ? F.over_ruff : B);   // the pointed beard, on the chin, or lying on the ruff
  const out = beard ? B - T + 0.004 : 0;                             // the mouth in front of the beard
  bit(F.mouth_w, F.mouth_h, mouth, F.mouth_y, 0, T, out);
  if ((F.smile || []).includes(kind)) for (const sx of [-1, 1]) bit(F.smile_corner, F.smile_corner, mouth, F.mouth_y - F.smile_corner * 0.7, sx * (F.mouth_w / 2 + F.smile_corner / 2 - 0.003), T, out);   // a closed smile: the corners up
  const G = F.glasses;                                               // round wire spectacles round each eye, and a bridge between
  if (G && (G.kinds || []).includes(kind)) {
    const t = G.t, gap = G.gap, w = F.eye_w + 2 * (gap + t), ht = F.eye_h + 2 * (gap + t), y0 = F.eye_y - gap - t, d = T + 0.006;
    for (const sx of [-1, 1]) {
      const x = sx * F.eye_x;
      bit(w, t, G.col, y0, x, d); bit(w, t, G.col, y0 + ht - t, x, d);
      bit(t, ht, G.col, y0, x - (w - t) / 2, d); bit(t, ht, G.col, y0, x + (w - t) / 2, d);
    }
    bit(2 * F.eye_x - w, t, G.col, y0 + t, 0, d);
  }
}
function makeFigure(L, name, head, kind) {
  const P = VOX.people, h = VOX.scale.person_height * (L.scale || 1), g = new THREE.Group(), parts = partsOut = [];
  const at = (o, x, z) => { o.position.x = x * h; o.position.z = z * h; return o; };
  const sr = L.skin_range || [0, P.skin.length - 1], skin = P.skin[sr[0] + hash(name) % (sr[1] - sr[0] + 1)];
  const hairs = L.hair_range ? P.hair.slice(L.hair_range[0], L.hair_range[1] + 1) : P.hair, hair = L.hair || hairs[hash(name + 'h') % hairs.length];
  const legH = 0.40 * h, bodyH = 0.36 * h, headH = 0.20 * h, top = legH + bodyH, crown = top + headH;
  const bare = !!L.bare_chest, body = bare ? skin : L.body, sleeves = bare ? skin : (L.sleeves || L.cloak && L.cloak.col || L.coat && L.coat.col || body);
  const knee = L.long_legs ? legH : legH * 0.5, shoeH = 0.05 * h, feet = L.feet === 'bare' ? skin : (L.shoes || '#2a211a');
  const hipL = new THREE.Group(), hipR = new THREE.Group(), shL = new THREE.Group(), shR = new THREE.Group();
  hipL.position.set(-0.075 * h, legH, 0); hipR.position.set(0.075 * h, legH, 0);
  for (const hp of [hipL, hipR]) {
    hp.add(part(0.12 * h, knee, 0.13 * h, L.legs || L.skirt || L.body, 0));   // breeches (or drawers) to the knee, or hose all the way; under a skirt, the skirt's colour
    if (knee < legH - shoeH) hp.add(part(0.105 * h, legH - knee - shoeH, 0.115 * h, L.shins === 'bare' ? skin : (L.hose || L.legs), -knee));
    hp.add(at(part(0.115 * h, shoeH, 0.15 * h, feet, -(legH - shoeH)), 0, 0.012));
  }
  shL.position.set(-0.2 * h, top - 0.02 * h, 0); shR.position.set(0.2 * h, top - 0.02 * h, 0);
  for (const sh of [shL, shR]) sh.add(part(0.1 * h, 0.28 * h, 0.11 * h, sleeves, 0), part(0.085 * h, 0.06 * h, 0.095 * h, skin, -0.28 * h));
  g.add(hipL, hipR, shL, shR, part(0.3 * h, bodyH, 0.17 * h, body, top));
  if (L.vest) g.add(at(part(0.31 * h, bodyH * 0.8, 0.12 * h, L.vest, top - 0.02 * h), 0, 0.03));
  if (L.belt) g.add(part(0.31 * h, 0.035 * h, 0.18 * h, L.belt, legH + 0.07 * h));
  if (L.skirt) g.add(part(0.32 * h, legH - 0.04 * h, 0.22 * h, L.skirt, legH + 0.03 * h));   // to the ankle: a woman's skirt, a friar's habit
  if (L.drawers) g.add(part(0.31 * h, 0.08 * h, 0.18 * h, L.drawers, legH + 0.04 * h));   // a cloth round the hips over bare legs
  if (L.apron) { const a = L.apron, ln = a.long ? bodyH * 0.55 + legH * 0.75 : bodyH * 0.55 + legH * 0.45; g.add(at(part(0.25 * h, ln, 0.02 * h, a.col, top - 0.06 * h), 0, 0.095)); }
  for (const o of [L.coat, L.cloak]) {                               // a long coat open in front, or a cloak from the shoulders that hides the arms' tops
    if (!o) continue;
    const cl = o === L.cloak, ln = bodyH + legH * (o.to === 'shin' ? 0.78 : 0.5), wd = cl ? 0.36 : 0.34, fl = cl ? 0.12 : 0.085;
    g.add(at(part(wd * h, ln, 0.03 * h, o.col, top + 0.015 * h), 0, -0.1),
      at(part(0.03 * h, ln, 0.2 * h, o.col, top + 0.015 * h), -wd / 2 + 0.015, 0), at(part(0.03 * h, ln, 0.2 * h, o.col, top + 0.015 * h), wd / 2 - 0.015, 0),
      at(part(fl * h, ln, 0.025 * h, o.col, top + 0.015 * h), -wd / 2 + fl / 2, 0.1), at(part(fl * h, ln, 0.025 * h, o.col, top + 0.015 * h), wd / 2 - fl / 2, 0.1));
    if (cl) g.add(part(wd * h, 0.06 * h, 0.22 * h, o.col, top + 0.03 * h), at(part(0.06 * h, 0.04 * h, 0.02 * h, o.clasp || '#c9a23a', top - 0.01 * h), 0, 0.115));
  }
  if (L.ruff) g.add(part(0.26 * h, 0.045 * h, 0.24 * h, L.ruff, top + 0.035 * h));
  if (L.chain) g.add(at(part(0.2 * h, 0.03 * h, 0.012 * h, L.chain, top - 0.02 * h), 0, 0.09), at(part(0.06 * h, 0.06 * h, 0.012 * h, L.chain, top - 0.05 * h), 0, 0.092));
  g.add(part(0.2 * h, headH, 0.19 * h, skin, crown));                 // the head, and its face (people.face)
  addFace(g, h, crown, skin, hair, kind, name, !!L.ruff);
  const H = L.hat || {}, c = H.col, acc = head ? accentOf(L, name) : null;
  const band = (w, d, y) => { const bc = acc && acc.band ? acc.col : H.band; if (bc) g.add(part(w * h, (acc && acc.band ? 0.045 : 0.025) * h, d * h, bc, y0 + y * h)); };
  if (acc && acc.sash) g.add(part(0.32 * h, 0.065 * h, acc.deep * h, acc.col, legH + 0.11 * h));   // over an apron it stands proud of it
  const backHair = (dn) => g.add(at(part(0.21 * h, dn * h, 0.05 * h, hair, crown - 0.005 * h), 0, -0.075));
  if (L.tonsure) { backHair(0.12); g.add(at(part(0.03 * h, 0.08 * h, 0.17 * h, hair, crown - 0.04 * h), -0.095, -0.01), at(part(0.03 * h, 0.08 * h, 0.17 * h, hair, crown - 0.04 * h), 0.095, -0.01)); }
  else if (!H.type) {
    const st = L.hair_style;                                         // 'long': to the shoulders, a lock down each side of the face (the line-up's girl); 'bun': pulled back into a bun (Doña Dhyna Luna, as María)
    backHair(st === 'long' ? 0.3 : 0.13); g.add(part(0.21 * h, 0.035 * h, 0.2 * h, hair, crown + 0.03 * h));
    if (st === 'long') for (const sx of [-1, 1]) g.add(at(part(0.025 * h, 0.17 * h, 0.12 * h, hair, crown + 0.01 * h), sx * 0.11, -0.03));
    if (st === 'bun') g.add(at(part(0.1 * h, 0.09 * h, 0.07 * h, hair, crown - 0.03 * h), 0, -0.13));
  }
  else if (H.type !== 'scarf' && H.type !== 'morion') backHair(0.08);
  if (L.hood) g.add(at(part(0.22 * h, 0.1 * h, 0.08 * h, L.hood, top + 0.06 * h), 0, -0.11));
  const y0 = crown;
  if (H.type === 'wide' || H.type === 'plumed') {
    const b = H.type === 'wide' ? 0.42 : 0.36;
    g.add(part(b * h, 0.03 * h, (b - 0.02) * h, c, y0 + 0.03 * h), part(0.22 * h, 0.09 * h, 0.21 * h, c, y0 + 0.12 * h));
    band(0.225, 0.215, 0.07);
    if (H.plume) g.add(at(part(0.05 * h, 0.13 * h, 0.09 * h, H.plume, y0 + 0.2 * h), 0.1, -0.03));
  } else if (H.type === 'capotain') {                                // the tall hat that tapers
    g.add(part(0.34 * h, 0.03 * h, 0.32 * h, c, y0 + 0.03 * h), part(0.22 * h, 0.11 * h, 0.21 * h, c, y0 + 0.14 * h), part(0.18 * h, 0.09 * h, 0.17 * h, c, y0 + 0.23 * h));
    band(0.225, 0.215, 0.07);
  } else if (H.type === 'straw') {                                   // rounded, wide, with a crown
    g.add(part(0.42 * h, 0.025 * h, 0.4 * h, c, y0 + 0.025 * h), part(0.32 * h, 0.02 * h, 0.3 * h, c, y0 + 0.045 * h), part(0.2 * h, 0.07 * h, 0.19 * h, c, y0 + 0.11 * h), part(0.13 * h, 0.03 * h, 0.12 * h, c, y0 + 0.14 * h));
    band(0.205, 0.195, 0.075);
  } else if (H.type === 'slouch') {                                  // a soft wide brim that drops in front
    g.add(part(0.42 * h, 0.03 * h, 0.36 * h, c, y0 + 0.04 * h), at(part(0.4 * h, 0.03 * h, 0.08 * h, c, y0 + 0.015 * h), 0, 0.2), part(0.22 * h, 0.09 * h, 0.21 * h, c, y0 + 0.12 * h));
    band(0.225, 0.215, 0.07);
  } else if (H.type === 'cap') {
    g.add(part(0.23 * h, 0.06 * h, 0.22 * h, c, y0 + 0.05 * h), at(part(0.2 * h, 0.02 * h, 0.06 * h, c, y0 + 0.005 * h), 0, 0.12));
  } else if (H.type === 'morion') {                                  // the steel helmet: a brim curving up, a dome, a comb
    g.add(part(0.3 * h, 0.03 * h, 0.36 * h, c, y0 + 0.02 * h), at(part(0.3 * h, 0.04 * h, 0.05 * h, c, y0 + 0.05 * h), 0, 0.17), at(part(0.3 * h, 0.04 * h, 0.05 * h, c, y0 + 0.05 * h), 0, -0.17),
      part(0.22 * h, 0.09 * h, 0.22 * h, c, y0 + 0.11 * h), part(0.04 * h, 0.07 * h, 0.24 * h, c, y0 + 0.18 * h));
  } else if (H.type === 'scarf') {                                   // a headscarf over the hair, down the back
    g.add(part(0.23 * h, 0.05 * h, 0.22 * h, c, y0 + 0.04 * h), at(part(0.23 * h, 0.22 * h, 0.05 * h, c, y0), 0, -0.09),
      at(part(0.025 * h, 0.15 * h, 0.17 * h, c, y0), -0.11, -0.01), at(part(0.025 * h, 0.15 * h, 0.17 * h, c, y0), 0.11, -0.01));
  }
  const U = { hipL, hipR, shL, shR, parts, top: y0 + 0.2 * h, stride: L.skirt || L.cloak || (L.coat && L.coat.to === 'shin') ? 0.5 : 1 };
  const K = L.carry, kc = (L.carry_col || {});
  if (K === 'pike') {                                                // held upright in the right hand (-x), taller than he is
    shL.add(at(part(0.03 * h, 2.02 * h, 0.03 * h, kc.shaft || '#7a5a3a', 1.28 * h), 0, 0.06), at(part(0.045 * h, 0.16 * h, 0.02 * h, kc.head || '#b9bec4', 1.44 * h), 0, 0.06), at(part(0.13 * h, 0.03 * h, 0.02 * h, kc.head || '#b9bec4', 1.33 * h), 0, 0.06));
    U.holdL = 0;
  } else if (K === 'jar') {                                          // a clay jar carried at the left hip by its neck, as in the line-up (studio QA 2026-12-21: on the shoulder, with the arm up, it read as a raised fist)
    shR.add(at(part(0.08 * h, 0.04 * h, 0.08 * h, kc.jar || '#b0683a', -0.2 * h), 0.05, 0.02), at(part(0.16 * h, 0.2 * h, 0.16 * h, kc.jar || '#b0683a', -0.24 * h), 0.05, 0.02));
    U.holdR = -0.25;
  } else if (K === 'bundle') {                                       // a bale on the head, steadied with the left hand
    g.add(part(0.3 * h, 0.14 * h, 0.24 * h, kc.bundle || '#e3d6b0', y0 + 0.15 * h), part(0.31 * h, 0.02 * h, 0.04 * h, kc.cord || '#7a5a3a', y0 + 0.16 * h), part(0.04 * h, 0.15 * h, 0.25 * h, kc.cord || '#7a5a3a', y0 + 0.155 * h));
    shR.position.x = 0.21 * h; U.holdR = Math.PI; U.top = y0 + 0.2 * h;
  } else if (K === 'basket') {                                       // on the left arm, at the hip
    shR.add(at(part(0.15 * h, 0.1 * h, 0.13 * h, kc.basket || '#a8824e', -0.2 * h), 0.04, 0.06));
    U.holdR = 0;
  } else if (K === 'tray') {                                         // a tray of wares held out in front with both hands (studio QA 2026-12-21: wider and lower, so it is not read as a pouch)
    g.add(at(part(0.42 * h, 0.025 * h, 0.18 * h, kc.tray || '#a8824e', legH + 0.16 * h), 0, 0.21), at(part(0.1 * h, 0.04 * h, 0.07 * h, kc.wares || '#d8c47a', legH + 0.2 * h), -0.09, 0.21), at(part(0.09 * h, 0.035 * h, 0.07 * h, kc.wares2 || '#a8503a', legH + 0.195 * h), 0.1, 0.2), at(part(0.07 * h, 0.03 * h, 0.06 * h, kc.wares3 || '#6b8a3a', legH + 0.19 * h), 0.01, 0.23));
    U.holdL = -0.9; U.holdR = -0.9;
  } else if (K === 'rod') {                                          // the cloth seller's measure, held across both hands in front (concept_trades)
    const cy = VOX.scale.block * 1.55, pv = new THREE.Group(); g.add(pv); U.rodPivot = pv;   // on the counter's top (buildStall: B * 1.4 and its lip); the pivot is turned along the counter at spawn (studio QA: across it, through the post, in the air)
    const r = new THREE.Group(); r.position.set(0, cy + 0.04, 0.5); pv.add(r); r.add(part(0.025, 0.025, 0.5, kc.rod || '#7a5a3a', 0)); U.rod = r; U.rodZ = 0.5;
    pv.add(at(part(0.13, 0.012, 0.5, kc.cloth || '#3a64a8', cy + 0.012), 0, 0.55));
    U.holdL = -1.2; U.holdR = -1.2;
  } else if (K === 'paper') {                                        // the crier's paper, held up to read in both hands; hidden while he walks
    const r = new THREE.Group(); r.position.set(0, top + 0.1 * h, 0.28 * h); g.add(r);
    r.add(part(0.26 * h, 0.28 * h, 0.015 * h, kc.paper || '#f0ead8', 0), part(0.28 * h, 0.04 * h, 0.04 * h, kc.roll || '#ddd3b8', 0.02 * h), part(0.28 * h, 0.04 * h, 0.04 * h, kc.roll || '#ddd3b8', -0.26 * h));
    U.paper = r;
  } else if (K === 'drum') {                                         // a drum on a strap at the belly, a stick in each hand
    const y = legH + 0.32 * h;
    g.add(at(part(0.25 * h, 0.2 * h, 0.21 * h, kc.drum || '#7a2e22', y), 0, 0.19), at(part(0.26 * h, 0.025 * h, 0.22 * h, kc.skin || '#e8dcc0', y + 0.012 * h), 0, 0.19),
      at(part(0.26 * h, 0.03 * h, 0.22 * h, kc.hoop || '#c8a060', y - 0.17 * h), 0, 0.19), at(part(0.05 * h, bodyH, 0.18 * h, kc.strap || '#4a3020', top + 0.01 * h), -0.07, 0));
    for (const sh of [shL, shR]) sh.add(at(part(0.022 * h, 0.022 * h, 0.24 * h, kc.sticks || '#d8c8a0', -0.3 * h), 0, 0.1));
    U.holdL = -0.75; U.holdR = -0.75;
  } else if (K === 'goad') {                                         // the carter's long stick, held upright and leaning forward
    shL.add(at(part(0.025 * h, 1.8 * h, 0.025 * h, kc.goad || '#8a6a44', 1.1 * h), 0, 0.06));
    U.holdL = -0.35;
  } else if (K === 'net') {                                          // a throwing net hanging from the hand, bunched: a bell of mesh widening to its weighted hem (a cone, not a cage: Daniel's fix); a basket of fish at the feet
    const j = new THREE.Group(); j.position.set(0, -0.32 * h, 0.02 * h); shL.add(j); U.net = j;
    const nc = kc.net || '#cfc8b4', nd = kc.net_dark || '#b4ad98';
    for (let k = 0; k < 10; k++) {                                   // strands of mesh hanging from the hand and splaying to the hem, a weight at each foot
      const sj = new THREE.Group(); sj.rotation.set(0.32 + (k % 2) * 0.06, 0, 0, 'YXZ'); sj.rotation.y = k * Math.PI / 5; j.add(sj);
      sj.add(at(part(0.055 * h, 0.44 * h, 0.012 * h, k % 2 ? nd : nc, 0), 0, 0.012), at(part(0.03 * h, 0.03 * h, 0.03 * h, kc.weights || '#4a4a48', -0.43 * h), 0, 0.015));
    }
    j.add(part(0.06 * h, 0.05 * h, 0.06 * h, nd, 0.01 * h));          // the gathered top in the fist
    g.add(at(part(0.22 * h, 0.12 * h, 0.17 * h, kc.basket || '#a8824e', 0.12 * h), 0.32, 0.12), at(part(0.18 * h, 0.03 * h, 0.13 * h, kc.fish || '#b8c0c8', 0.14 * h), 0.32, 0.12));
    U.holdL = -0.5;
  } else if (K === 'fishboard') {                                    // a low board of fish before him, and one held up by the tail
    const by = 0.42 * h;
    g.add(at(part(0.66 * h, 0.035 * h, 0.28 * h, kc.board || '#8a6a44', by), 0, 0.36));
    for (const [x, z] of [[-0.29, 0.25], [0.29, 0.25], [-0.29, 0.47], [0.29, 0.47]]) g.add(at(part(0.04 * h, by - 0.035 * h, 0.04 * h, kc.board || '#8a6a44', by - 0.035 * h), x, z));
    for (let i = 0; i < 5; i++) g.add(at(part(0.07 * h, 0.035 * h, 0.2 * h, i % 2 ? kc.fish_dark || '#8a949c' : kc.fish || '#b8c0c8', by + 0.035 * h), -0.24 + i * 0.12, 0.36 + (i % 2 ? 0.02 : -0.02)));
    const j = new THREE.Group(); j.position.set(0, -0.33 * h, 0.01 * h); shR.add(j); U.fish = j;
    j.add(part(0.06 * h, 0.2 * h, 0.035 * h, kc.fish || '#b8c0c8', 0), part(0.1 * h, 0.04 * h, 0.025 * h, kc.fish_dark || '#8a949c', 0.03 * h), part(0.04 * h, 0.05 * h, 0.04 * h, kc.fish_dark || '#8a949c', -0.2 * h));
  } else if (K === 'flatbasket') {                                   // cassava bread in a flat basket on the head, steadied with one hand
    g.add(part(0.42 * h, 0.04 * h, 0.42 * h, kc.basket || '#b08a50', y0 + 0.05 * h), part(0.3 * h, 0.03 * h, 0.3 * h, kc.bread || '#ead9a6', y0 + 0.08 * h), at(part(0.24 * h, 0.03 * h, 0.24 * h, kc.bread_edge || '#d4bf86', y0 + 0.11 * h), 0.03, -0.02));
    shR.position.x = 0.21 * h; U.holdR = Math.PI; U.top = y0 + 0.15 * h;
  }
  g.userData = U;
  return g;
}

/* A woman of the market in her own look (plan B1; studio/voxels.json, people.maria_mulata, from her approved concept
   with QA's fixes, 2026-12-18): a long dress over the legs, short sleeves, a coral necklace, hair pulled back in a
   bun, a flat basket of fruit and flowers on a cloth pad on her head, steadied with her left hand, a clay jug at her right hip. Her
   colours are her entry's, skin included, not the name's. Her face as every person's (people.face), with her closed smile. */
function makeSeller(L, kind) {
  const h = VOX.scale.person_height, g = new THREE.Group(), parts = partsOut = [], at = (o, x, z) => { o.position.x = x * h; o.position.z = z * h; return o; };
  const legH = 0.40 * h, bodyH = 0.36 * h, headH = 0.20 * h, top = legH + bodyH, crown = top + headH, dress = L.dress, skin = L.skin;
  const hipL = new THREE.Group(), hipR = new THREE.Group(), shL = new THREE.Group(), shR = new THREE.Group();
  hipL.position.set(-0.07 * h, legH, 0); hipR.position.set(0.07 * h, legH, 0);
  for (const hp of [hipL, hipR]) hp.add(part(0.11 * h, legH - 0.05 * h, 0.12 * h, dress, 0), part(0.1 * h, 0.05 * h, 0.14 * h, skin, -(legH - 0.05 * h)));   // the hem's swing, and bare feet under it
  shL.position.set(-0.19 * h, top - 0.02 * h, 0); shR.position.set(0.19 * h, top - 0.02 * h, 0);
  for (const sh of [shL, shR]) sh.add(part(0.1 * h, 0.11 * h, 0.11 * h, dress, 0), part(0.085 * h, 0.23 * h, 0.095 * h, skin, -0.11 * h));   // short sleeves, bare arms
  // a box person faces +z, so her left is +x (shR) and her right -x (shL): the left hand up at the basket's side, beside
  // its rim and not through it (held there: userData.holdR); the right arm a little out, round the jug (studio QA 2026-12-18)
  shL.rotation.z = -0.12;
  g.add(hipL, hipR, shL, shR,
    part(0.28 * h, bodyH, 0.17 * h, dress, top),                     // bodice
    part(0.34 * h, legH - 0.03 * h, 0.24 * h, dress, legH + 0.02 * h),   // the skirt, to the ankle
    part(0.2 * h, headH, 0.19 * h, skin, crown),
    part(0.205 * h, 0.03 * h, 0.195 * h, L.coral, top + 0.015 * h),  // the necklace round the neck
    part(0.17 * h, 0.03 * h, 0.16 * h, L.pad || dress, crown + 0.03 * h),   // the rolled cloth the basket rests on (dark hair there read as a visor under a brim)
    // hair pulled back: one mass over the back half of the head, down to the nape, and a bun on it (a narrower band
    // floated at eye level and read as an eye patch or goggles, studio QA 2026-12-18)
    at(part(0.21 * h, 0.17 * h, 0.11 * h, L.hair, crown + 0.005 * h), 0, -0.045),
    at(part(0.1 * h, 0.09 * h, 0.07 * h, L.hair, crown - 0.03 * h), 0, -0.13));
  addFace(g, h, crown, skin, L.hair, kind, 'María', !!L.ruff);
  const B = crown + 0.08 * h;                                        // the basket's rim
  g.add(at(part(0.28 * h, 0.05 * h, 0.22 * h, L.basket, B), 0, -0.02),   // no wider than her head in front; her hand at its side
    at(part(0.11 * h, 0.05 * h, 0.08 * h, L.fruit, B + 0.05 * h), -0.06, 0.03),        // a papaya cut open
    at(part(0.15 * h, 0.07 * h, 0.08 * h, L.fruit_skin, B + 0.07 * h), 0.05, -0.05),   // and a whole one
    at(part(0.055 * h, 0.06 * h, 0.055 * h, L.flowers, B + 0.06 * h), 0.1, 0.05),
    at(part(0.055 * h, 0.06 * h, 0.055 * h, L.flowers, B + 0.06 * h), -0.1, -0.09),
    at(part(0.055 * h, 0.05 * h, 0.055 * h, L.flowers, B + 0.05 * h), 0.02, 0.06));
  g.add(at(part(0.13 * h, 0.15 * h, 0.13 * h, L.jug, legH + 0.1 * h), -0.27, -0.02),    // the jug at her right hip, against the dress
    at(part(0.06 * h, 0.04 * h, 0.06 * h, L.jug, legH + 0.14 * h), -0.27, -0.02));
  g.userData = { hipL, hipR, shL, shR, parts, top: B + 0.08 * h, holdL: 0, holdR: Math.PI, stride: 0.4 };
  return g;
}

const actors = new Map();                                          // name -> actor

/* The city's shadow is drawn once (studio/voxels.json, light.shadows), so a person casts none: each gets a dark disc
   under the feet instead, all of them one instanced mesh and one draw call. */
let SHADOW_MODE = 'once', SHADOW_ONCE = true, blobs = null;
const blobM = new THREE.Matrix4();
function updateBlobs() {
  if (!SHADOW_ONCE) return;
  if (!blobs || blobs.instanceMatrix.count < actors.size) {
    const S = (VOX.light.shadows || {}).blob || {}, r = (S.size || 0.8) * VOX.scale.person_height / 2;
    if (blobs) { scene.remove(blobs); blobs.geometry.dispose(); blobs.material.map.dispose(); blobs.material.dispose(); }
    const g = new THREE.PlaneGeometry(2 * r, 2 * r); g.rotateX(-Math.PI / 2);
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;      // a round patch that fades to nothing at its edge
    const cx = cv.getContext('2d'), fade = cx.createRadialGradient(32, 32, 32 * (S.core == null ? 0.35 : S.core), 32, 32, 32);
    fade.addColorStop(0, 'rgba(255,255,255,1)'); fade.addColorStop(1, 'rgba(255,255,255,0)');
    cx.fillStyle = fade; cx.fillRect(0, 0, 64, 64);
    blobs = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: S.color || '#22323c', map: new THREE.CanvasTexture(cv), transparent: true, opacity: S.opacity == null ? 0.4 : S.opacity, depthWrite: false }), Math.max(256, actors.size * 2));
    blobs.frustumCulled = false; blobs.renderOrder = 1;
    scene.add(blobs);
  }
  let i = 0;
  for (const a of actors.values()) { blobM.makeTranslation(a.x, a.in ? -50 : 0.02, a.z); blobs.setMatrixAt(i++, blobM); }
  blobs.count = i; blobs.instanceMatrix.needsUpdate = true;
}
function makeActor(name, kind, at, house, face) {
  const g = makePerson(kind, name, house, face);
  const a = { name, kind, g, x: at[0] + 0.5, z: at[1] + 0.5, path: [], plan: [], wait: 0, salt: hash(name), house,
              speed: house ? 2.2 : 1.1, moving: 0, tag: null, bubble: null, bubbleUntil: 0 };
  g.position.set(a.x, 0, a.z);
  peopleDirty = true;
  if (house) {
    a.tag = document.createElement('div'); a.tag.className = 'tag hide'; a.tag.textContent = name; $('labels').appendChild(a.tag);
  }
  actors.set(name, a);
  return a;
}
function spawnCrowd() {
  for (let i = 0; i < CROWD && walkList.length; i++) {
    const kinds = (VOX.people || {}).crowd || ['vecino', 'campesino', 'artesano', 'vecino', 'mercader'];   // who walks the streets (people.crowd)
    const idx = walkList[(rand() * walkList.length) | 0];
    const a = makeActor('·' + i, kinds[i % kinds.length], [idx % COLS, (idx / COLS) | 0], false);
    a.nest = [idx % COLS, (idx / COLS) | 0];                         // her door: where she goes in at night or when the town is gloomy, and comes out again
    a.rank = (hash(a.name + 'rank') % 1000) / 1000; a.pull = (hash(a.name + 'pull') % 1000) / 1000;
  }
}
/* Crowds that follow the city (docs/view/VISTA_PLAN.md, A4; the isometric page's rules, docs/view/FX_PLAN.md stage 2). The
   server sends three figures each turn (state.crowd): the market's pull (this turn's trade against the usual), the
   wharf's (fleets come home) and the city's contentment. Of the nameless crowd, a share is out of doors: all by
   day, fewer at dusk and at night, fewer again when the town is unhappy; the rest go in at their own door. Of
   those out, some are drawn to the stalls and some to the piers, by the pulls, and mill there; the others stroll
   near home. Rain sends people in by its own rule, as before. Only walkable tiles are used: nobody on water or a
   roof. Numbers in voxels.json, weather.crowd. ?crowd=N sets how many there are.
   Going in (studio QA of A4, 2026-12-17: at the stream's pace the night never emptied a busy market, because each
   walked to her own door anywhere on the map): as on the isometric page, a few steps to the nearest door and a
   fade. A door is a street tile beside a house, shop, church or hall that stands (weather.crowd.doors), found
   within door_r steps; she hurries to it, and is in after go_in_s seconds at most (go_in_turn of the turn at a fast
   pace, where the night is only a few seconds long), wherever she is by then. In the
   morning she comes out of the same door. Her stroll still keeps near her first door (a.nest), so the town does
   not drain towards the middle. */
const CROWD_MARKET_SPRITES = /^(puesto|mercado)/, CROWD_WHARF_SPRITES = /^(muelle|tinglado|grua)/;
let crowdPull = { market: 0.5, wharf: 0, content: 1 }, crowdSpots = null, crowdInit = false;
function crowdGround() {                                            // each crowd's ground: every walkable tile round its stalls (or piers, sheds, cranes, ships at a pier)
  const K = (VOX.weather || {}).crowd || {}, R = K.spot_r == null ? 2 : K.spot_r, RS = K.ship_r == null ? 3 : K.ship_r;
  const round = (p, r, list) => { for (let j = -r; j < (p.d || 1) + r; j++) for (let i = -r; i < (p.w || 1) + r; i++) {
    const c = p.c + i, rr = p.r + j;
    if (c >= 0 && rr >= 0 && c < COLS && rr < ROWS && walk[rr * COLS + c]) list.push([c, rr]);   // ground two pieces share counts twice
  } };
  crowdSpots = { rev: MAP.rev, market: [], wharf: [], door: new Uint8Array(COLS * ROWS) };
  const P = MAP.placements || [], wharfs = P.filter(p => CROWD_WHARF_SPRITES.test(p.sprite)), lm = MAP.landmarks || {};
  for (const p of P) {
    if (CROWD_MARKET_SPRITES.test(p.sprite)) round(p, R, crowdSpots.market);
    else if (CROWD_WHARF_SPRITES.test(p.sprite)) round(p, R, crowdSpots.wharf);
    else if (p.ship && wharfs.some(q => Math.abs(q.c - p.c) < 8 && Math.abs(q.r - p.r) < 8)) round(p, RS, crowdSpots.wharf);   // moored at a pier: people go to meet it
  }
  crowdSpots.stalls = new Set(crowdSpots.market.map(([c, r]) => r * COLS + c));
  const DOOR = new RegExp(K.doors || '^(casa|casona|bohio|rancho|choza|escritorio|taberna|posada|meson|panaderia|confiteria|taller|sastreria|botica|bodega|granero|tinglado|hacienda|iglesia|convento|hospital|cabildo|aduana|matadero|portales)');
  for (const p of P) {                                               // every street tile beside a building one can go into: a door
    if (!DOOR.test(p.sprite) || (p.stage && p.stage !== 'descuidada')) continue;   // nobody goes into a ruin, a burnt house or a site
    const w = p.w || 1, d = p.d || 1;
    for (let j = -1; j <= d; j++) for (let i = -1; i <= w; i++) {
      if ((i < 0 || i >= w) === (j < 0 || j >= d)) continue;           // the four sides, not the corners or the plot
      const c = p.c + i, rr = p.r + j;
      if (c >= 0 && rr >= 0 && c < COLS && rr < ROWS && walk[rr * COLS + c]) crowdSpots.door[rr * COLS + c] = 1;
    }
  }
  if (!crowdSpots.market.length && lm.market) round({ c: lm.market[0] * VS - 2, r: lm.market[1] * VS - 2, w: 5, d: 5 }, 0, crowdSpots.market);   // a map with no stalls
  if (!crowdSpots.wharf.length && lm.dock) round({ c: lm.dock[0] * VS - 2, r: lm.dock[1] * VS - 2, w: 5, d: 5 }, 0, crowdSpots.wharf);
}
function crowdOut(p) {                                               // the share of the crowd out of doors at this hour of the turn's day, and in this mood
  const K = (VOX.weather || {}).crowd || {}, night = K.night == null ? 0.25 : K.night, gloom = K.gloom == null ? 0.45 : K.gloom;
  const sad = K.sad == null ? 0.35 : K.sad, glad = K.glad == null ? 0.75 : K.glad;
  const day = p < 0.08 ? night + (1 - night) * p / 0.08 : p < 0.66 ? 1 : p < 0.84 ? 1 - (1 - night) * (p - 0.66) / 0.18 : night;   // with the sky: dusk is 0.68-0.84
  const c = Math.max(0, Math.min(1, (crowdPull.content - sad) / (glad - sad)));
  return day * (gloom + (1 - gloom) * c);
}
function doorPath(from, R) {                                         // the way to the nearest door within R steps ([] if she stands at one), or null
  const door = crowdSpots.door; from = snapWalk(from);
  const s = from[1] * COLS + from[0];
  if (door[s]) return [];
  const prev = new Map([[s, -1]]); let ring = [s];
  for (let d = 0; d < R && ring.length; d++) {
    const next = [];
    for (const cur of ring) {
      const cc = cur % COLS, cr = (cur / COLS) | 0;
      for (const [dc, dr] of DIRS4) {
        const nc = cc + dc, nr = cr + dr, n = nr * COLS + nc;
        if (nc < 0 || nr < 0 || nc >= COLS || nr >= ROWS || !walk[n] || prev.has(n)) continue;
        prev.set(n, cur);
        if (door[n]) { const path = []; for (let k = n; k !== s; k = prev.get(k)) path.push([k % COLS, (k / COLS) | 0]); return path.reverse(); }
        next.push(n);
      }
    }
    ring = next;
  }
  return null;
}
function crowdTile(a) { return a.pool && a.pool.length ? a.pool[(rand() * a.pool.length) | 0] : null; }
function updateCrowd(now) {
  if (!MAP || SHEET) return;
  if (!crowdSpots || crowdSpots.rev !== MAP.rev) crowdGround();
  const K = (VOX.weather || {}).crowd || {}, p = DAYP, out = FX ? crowdOut(p) : 1, open = FX && p > 0.08 && p < 0.72;   // the stalls and the wharf draw by day; at night the few out stroll. fx=0: everyone out, near home (before A4)
  const w = open && crowdSpots.wharf.length ? (K.wharf_base == null ? 0.03 : K.wharf_base) + (K.wharf == null ? 0.22 : K.wharf) * crowdPull.wharf : 0;
  const m = open && crowdSpots.market.length ? (K.market == null ? 0.4 : K.market) * crowdPull.market : 0;
  let trips = crowdInit ? (K.trips || 1) : 1e9;                      // a walk across town is a path search: one set out a frame
  let doors = K.in_trips == null ? 12 : K.in_trips;                  // the search for a door is a short one: several a frame
  const R = K.door_r == null ? 6 : K.door_r, GO = Math.min(K.go_in_s == null ? 2.5 : K.go_in_s, (K.go_in_turn == null ? 0.1 : K.go_in_turn) * SPEED) * 1000, FADE = (K.fade_s == null ? 0.5 : K.fade_s) * 1000;
  const WALK = 1.1, HURRY = K.go_in_hurry == null ? 1.5 : K.go_in_hurry;
  for (const a of actors.values()) {
    if (a.house || !a.nest) continue;
    const want = a.rank < out;
    if (!want) {
      if (a.home3) continue;                                         // in already
      if (!crowdInit) { a.home3 = true; a.door = a.nest; a.x = a.nest[0] + 0.5; a.z = a.nest[1] + 0.5; a.path = []; continue; }
      if (!a.goingIn) {
        if (doors-- <= 0) continue;
        const here = [Math.floor(a.x), Math.floor(a.z)], way = doorPath(here, R);
        a.goingIn = true; a.spot = undefined; a.pool = null; a.growAt = 0; a.fadeAt = 0; a.wait = now;
        a.path = way || []; a.door = way && way.length ? way[way.length - 1] : here;   // no door near: she goes in where she stands
        a.inBy = now + (way ? GO : 0); a.speed = WALK * HURRY;
      }
      if (!a.fadeAt && (!a.path.length || now >= a.inBy)) { a.fadeAt = now; a.path = []; }   // at the door, or out of time: in
      if (a.fadeAt) {
        const f = 1 - (now - a.fadeAt) / FADE;
        if (f > 0) a.g.scale.setScalar(f);
        else { a.home3 = true; a.goingIn = false; a.fadeAt = 0; a.speed = WALK; a.g.scale.setScalar(1); }
      }
      continue;
    }
    if (a.home3) {                                                   // out of the door she went in at
      const o = a.door || a.nest; a.home3 = false; a.x = o[0] + 0.5; a.z = o[1] + 0.5; a.path = []; a.wait = now + rand() * 1500;
      if (crowdInit) { a.growAt = now; a.g.scale.setScalar(0.01); }
    }
    if (a.goingIn) { a.goingIn = false; a.fadeAt = 0; a.speed = WALK; a.g.scale.setScalar(1); }   // the morning came before she was in
    if (a.growAt) { const f = (now - a.growAt) / FADE; if (f >= 1) { a.growAt = 0; a.g.scale.setScalar(1); } else a.g.scale.setScalar(Math.max(0.01, f)); }
    const spot = a.pull < w ? 'wharf' : a.pull < w + m ? 'market' : null;
    if (spot !== a.spot && trips > 0) {                              // drawn somewhere new: set out now, and mill round it on arrival
      trips--; a.spot = spot; a.pool = spot ? crowdSpots[spot] : null;
      const to = crowdTile(a);
      if (!crowdInit && to) { a.x = to[0] + 0.5; a.z = to[1] + 0.5; a.path = []; }   // a page just opened (or a still picture) finds the crowd already there
      else a.path = to ? findPath([Math.floor(a.x), Math.floor(a.z)], to, a.salt) : [];
      a.wait = now + 2500 + rand() * 6000;
    }
  }
  crowdInit = true;
  let nOut = 0, nM = 0, nW = 0, nAll = 0, nS = 0;                    // for tools and QA: how many of the crowd are out, drawn to the stalls, to the piers, and standing at the stalls now
  for (const a of actors.values()) if (!a.house && a.nest) {
    nAll++; if (a.home3) continue;
    nOut++; if (a.spot === 'market') nM++; else if (a.spot === 'wharf') nW++;
    if (crowdSpots.stalls.has(Math.floor(a.z) * COLS + Math.floor(a.x))) nS++;
  }
  const tag = nOut + '/' + nAll + ' market ' + nM + ' wharf ' + nW + ' stalls ' + nS;
  if (document.body.dataset.crowd !== tag) document.body.dataset.crowd = tag;
}
function wander(a, now) {                                          // the crowd: a short walk to somewhere near
  if (a.home3 || a.goingIn) return;
  if (a.pool && a.pool.length) {                                     // drawn to the stalls or the piers: mill round them
    const near = []; for (let k = 0; k < 10; k++) { const q = crowdTile(a); if (Math.abs(q[0] - a.x) + Math.abs(q[1] - a.z) < 14) near.push(q); }
    const q = near[0] || crowdTile(a);
    a.path = findPath([Math.floor(a.x), Math.floor(a.z)], q, a.salt); a.wait = now + 2500 + rand() * 6000; return;
  }
  const from = a.nest || [a.x, a.z];                                 // otherwise a stroll near her own door, so the town does not drain towards the middle
  for (let k = 0; k < 12; k++) {
    const idx = walkList[(rand() * walkList.length) | 0], c = idx % COLS, r = (idx / COLS) | 0;
    if (Math.abs(c - from[0]) + Math.abs(r - from[1]) > 24) continue;
    a.path = findPath([Math.floor(a.x), Math.floor(a.z)], [c, r], a.salt);
    break;
  }
  a.wait = now + 2000 + rand() * 6000;
}

/* Animals (docs/view/VISTA_PLAN.md, E; studio/voxels.json 'animals', from concept_animals, approved with fixes,
   Daniel, 2026-12-21). Block figures like the people's, one instanced mesh of their own: legs and wings hang from
   joints, so a dog trots, a hen pecks, a gull flaps. Dogs roam the streets near where they belong, some lying; hens,
   a rooster and chicks keep to a yard by the huts, the pigs too; a donkey with his pack saddle and two jars walks
   behind each water carrier; gulls and pelicans wheel over the harbour's water and stand on its piers; black
   vultures sit on the slaughterhouse and pick about it, turkey vultures soar over it. Birds and chickens are in at
   night, the flying birds in a squall too. A walker steps a tile at a time to a walkable neighbour, near its home:
   no path search. */
const animalsOn = () => Q.get('animals') !== '0' && !SHEET && !ROOM_Q && !(SHOT && Q.get('animals') !== '1');   // worked out when first needed: ROOM_Q is declared further down
let beasts = [], beastMesh = null, beastsFor = null, beastsKey = null;
const bPart = (g, w, h, d, c, x, y, z) => { const p = part(w, h, d, c, y); p.position.x = x; p.position.z = z; g.add(p); return p; };   // a box hung from its top at (x, y, z)
function joint(g, x, y, z) { const j = new THREE.Group(); j.position.set(x, y, z); g.add(j); return j; }
function beastFrame(kind) { const g = new THREE.Group(); partsOut = []; g.userData = { parts: partsOut, legs: [], kind }; return g; }
function legsOf(g, pts, h, w, col, hoof) { for (const [x, z, s] of pts) { const j = joint(g, x, h, z); bPart(j, w, h, w, col, 0, 0, 0); if (hoof) bPart(j, w * 1.05, 0.03, w * 1.05, hoof, 0, -h + 0.03, 0); j.userData.s = s; g.userData.legs.push(j); } }
function makeDog(coat, lying) {
  const A = VOX.animals.dog, [c, dk] = coat, g = beastFrame('dog'), L = 0.42, back = lying ? 0.14 : 0.34, legH = lying ? 0 : 0.18, z0 = L / 2;
  bPart(g, 0.13, back - legH, L, c, 0, back, 0); bPart(g, 0.135, 0.04, L * 0.5, dk, 0, back + 0.005, -0.03);   // the body and a darker saddle: a mongrel's coat
  if (lying) { for (const x of [-0.04, 0.04]) bPart(g, 0.045, 0.04, 0.16, c, x, 0.04, z0 + 0.06); }   // the forelegs out in front
  else legsOf(g, [[-0.045, z0 - 0.06, 1], [0.045, z0 - 0.06, -1], [-0.045, -z0 + 0.06, -1], [0.045, -z0 + 0.06, 1]], legH, 0.05, c);
  const hy = lying ? 0.15 : back + 0.08;
  bPart(g, 0.11, 0.1, 0.12, c, 0, hy, z0 + 0.04); bPart(g, 0.07, 0.05, 0.07, c, 0, hy - 0.05, z0 + 0.13); bPart(g, 0.04, 0.03, 0.02, A.nose, 0, hy - 0.05, z0 + 0.17);   // head, muzzle, nose
  for (const x of [-0.04, 0.04]) bPart(g, 0.03, 0.05, 0.03, dk, x, hy + 0.04, z0 + 0.01);   // the ears
  const t = joint(g, 0, lying ? 0.03 : back - 0.02, -z0); bPart(t, 0.03, 0.03, 0.14, c, 0, 0, -0.06); t.rotation.set(lying ? 0 : -0.6, lying ? 0.5 : 0, 0); g.userData.tail = t;   // lying, the tail along the ground
  return g;
}
function makeHen(rooster) {
  const A = VOX.animals.chicken, g = beastFrame('hen'), c = rooster ? A.rooster : A.hen, dk = rooster ? A.rooster_dark : A.hen_dark, lh = rooster ? 0.08 : 0.06;
  legsOf(g, [[-0.025, 0, 1], [0.025, 0, -1]], lh, 0.018, A.legs);
  bPart(g, 0.1, 0.09, 0.14, c, 0, lh + 0.09, 0); bPart(g, 0.104, 0.04, 0.1, dk, 0, lh + 0.04, -0.01);
  if (rooster) { bPart(g, 0.045, 0.07, 0.05, A.rooster_tail, 0, lh + 0.2, -0.08); bPart(g, 0.04, 0.06, 0.05, A.rooster_tail, 0, lh + 0.18, -0.12); bPart(g, 0.035, 0.06, 0.04, A.rooster_tail, 0, lh + 0.14, -0.155); }   // the sickle tail, stepping back and down (it read as a green head: studio QA)
  else bPart(g, 0.06, 0.06, 0.04, dk, 0, lh + 0.13, -0.08);          // the tail
  const n = joint(g, 0, lh + 0.09, 0.05); g.userData.neck = n;          // the head on its neck, to peck
  bPart(n, 0.06, 0.08, 0.06, c, 0, 0.08, 0.02); bPart(n, 0.022, rooster ? 0.05 : 0.03, rooster ? 0.06 : 0.04, A.comb, 0, rooster ? 0.12 : 0.1, 0.02);
  bPart(n, 0.03, 0.02, 0.04, A.beak, 0, 0.05, 0.065); bPart(n, 0.02, 0.03, 0.02, A.comb, 0, 0.03, 0.05);
  return g;
}
function makeChick() { const A = VOX.animals.chicken, g = beastFrame('chick'); legsOf(g, [[-0.012, 0, 1], [0.012, 0, -1]], 0.02, 0.01, A.legs); bPart(g, 0.05, 0.045, 0.06, A.chick, 0, 0.065, 0); const n = joint(g, 0, 0.065, 0.025); g.userData.neck = n; bPart(n, 0.035, 0.035, 0.035, A.chick, 0, 0.03, 0.01); bPart(n, 0.015, 0.01, 0.02, A.beak, 0, 0.015, 0.035); return g; }
function makePig() {
  const A = VOX.animals.pig, g = beastFrame('pig'), c = A.col;
  legsOf(g, [[-0.05, 0.1, 1], [0.05, 0.1, -1], [-0.05, -0.1, -1], [0.05, -0.1, 1]], 0.08, 0.045, c);
  bPart(g, 0.16, 0.13, 0.3, c, 0, 0.21, 0); bPart(g, 0.12, 0.1, 0.1, c, 0, 0.2, 0.18); bPart(g, 0.07, 0.06, 0.03, A.snout, 0, 0.15, 0.245);
  for (const x of [-0.04, 0.04]) bPart(g, 0.035, 0.035, 0.03, c, x, 0.23, 0.16);
  bPart(g, 0.02, 0.04, 0.02, c, 0, 0.22, -0.16);
  return g;
}
function makeDonkey() {
  const A = VOX.animals.donkey, g = beastFrame('donkey'), c = A.col, L = 0.6, w = 0.2, back = 0.55, legH = 0.3, z0 = L / 2;
  legsOf(g, [[-0.065, z0 - 0.07, 1], [0.065, z0 - 0.07, -1], [-0.065, -z0 + 0.07, -1], [0.065, -z0 + 0.07, 1]], legH, 0.07, c, A.dark);
  bPart(g, w, back - legH, L, c, 0, back, 0); bPart(g, w * 0.8, 0.05, L * 0.8, A.light, 0, legH + 0.05, 0);   // the body, a paler belly
  bPart(g, 0.1, 0.2, 0.12, c, 0, back + 0.13, z0 + 0.02); bPart(g, 0.03, 0.05, 0.16, A.dark, 0, back + 0.17, z0 - 0.01);   // the neck and its short mane
  bPart(g, 0.1, 0.1, 0.22, c, 0, back + 0.2, z0 + 0.14); bPart(g, 0.09, 0.08, 0.06, A.light, 0, back + 0.15, z0 + 0.26);   // the head and its pale muzzle
  bPart(g, 0.1, 0.025, 0.065, A.halter, 0, back + 0.14, z0 + 0.255); bPart(g, 0.106, 0.1, 0.02, A.halter, 0, back + 0.205, z0 + 0.1);   // the halter: a noseband and a cheek strap
  for (const x of [-0.03, 0.03]) bPart(g, 0.03, 0.13, 0.04, c, x, back + 0.33, z0 + 0.07);   // the long ears
  const t = joint(g, 0, back - 0.02, -z0); bPart(t, 0.03, 0.22, 0.03, A.dark, 0, 0, -0.01); g.userData.tail = t;
  bPart(g, w + 0.04, 0.05, 0.28, A.saddle, 0, back + 0.05, 0);       // the pack saddle: a frame on his back, two jars slung from it
  for (const z of [-0.1, 0.1]) for (const x of [-0.035, 0.035]) bPart(g, 0.03, 0.1, 0.03, A.saddle, x, back + 0.14, z);
  for (const s of [-1, 1]) { const x = s * (w / 2 + 0.07); bPart(g, 0.05, 0.04, 0.05, A.jar, x, back + 0.04, 0); bPart(g, 0.035, 0.006, 0.035, darker(A.jar, 0.5), x, back + 0.044, 0); bPart(g, 0.1, 0.05, 0.11, A.jar, x, back, 0); bPart(g, 0.13, 0.11, 0.15, A.jar, x, back - 0.05, 0); bPart(g, 0.08, 0.04, 0.09, A.jar, x, back - 0.16, 0); bPart(g, 0.016, 0.06, 0.016, A.halter, s * (w / 2 + 0.035), back + 0.06, 0); }   // two jars, each a neck, shoulder, belly and foot, slung by a cord
  return g;
}
function wingPair(g, span, chord, col, tip, y, edge) {             // two wings, each in two pieces: the arm from the shoulder, the hand from the wrist; a crank between (a straight board read as a toy aeroplane: studio QA)
  const out = [], arm = (span / 2 - 0.03) * 0.55, hand = (span / 2 - 0.03) * 0.45;
  for (const s of [-1, 1]) {
    const j = joint(g, s * 0.03, y, 0); bPart(j, arm, 0.018, chord, col, s * arm / 2, 0, 0);
    const o = joint(j, s * arm, 0, 0); bPart(o, hand, 0.018, chord * 0.78, col, s * hand / 2, 0, -chord * 0.08);
    if (tip) bPart(o, hand * 0.4, 0.02, chord * 0.7, tip, s * hand * 0.8, 0.001, -chord * 0.1);   // black only at the outer tip
    if (edge) { bPart(j, arm, 0.02, 0.06, edge, s * arm / 2, -0.001, -chord / 2 + 0.02); bPart(o, hand * 0.85, 0.02, 0.05, edge, s * hand * 0.45, -0.001, -chord * 0.47); }
    j.userData.s = s; j.userData.hand = o; out.push(j);
  }
  g.userData.wings = out;
}
function makeGull(flying) {
  const A = VOX.animals.gull, g = beastFrame('gull');
  if (flying) { bPart(g, 0.08, 0.07, 0.22, A.white, 0, 0, 0); bPart(g, 0.06, 0.06, 0.07, A.white, 0, 0.03, 0.13); bPart(g, 0.02, 0.02, 0.04, A.beak, 0, 0.01, 0.18); bPart(g, 0.05, 0.02, 0.07, A.white, 0, -0.005, -0.14); wingPair(g, A.span, 0.12, A.wing, A.tip, -0.01); }   // the tail a narrow wedge, not a tailplane
  else { legsOf(g, [[-0.02, 0, 1], [0.02, 0, -1]], 0.07, 0.015, A.legs); bPart(g, 0.08, 0.09, 0.17, A.white, 0, 0.16, 0); bPart(g, 0.086, 0.05, 0.14, A.wing, 0, 0.16, -0.02); bPart(g, 0.05, 0.02, 0.05, A.tip, 0, 0.13, -0.1); bPart(g, 0.06, 0.06, 0.06, A.white, 0, 0.22, 0.07); bPart(g, 0.02, 0.02, 0.04, A.beak, 0, 0.2, 0.12); }
  return g;
}
function makePelican(flying) {
  const A = VOX.animals.pelican, g = beastFrame('pelican');
  if (flying) { bPart(g, 0.12, 0.11, 0.34, A.body, 0, 0, 0); bPart(g, 0.07, 0.07, 0.08, A.head, 0, 0.04, 0.2); bPart(g, 0.035, 0.03, 0.24, A.bill, 0, 0.02, 0.36); bPart(g, 0.03, 0.03, 0.16, A.pouch, 0, -0.01, 0.33); wingPair(g, A.span, 0.22, A.wing, A.tip, -0.01); }   // the neck drawn in, the bill along the body, the feet tucked (the fix: in flight, not standing with wings up)
  else { legsOf(g, [[-0.03, 0, 1], [0.03, 0, -1]], 0.14, 0.03, A.legs); bPart(g, 0.14, 0.16, 0.26, A.body, 0, 0.3, 0); bPart(g, 0.15, 0.1, 0.2, A.wing, 0, 0.29, -0.03); bPart(g, 0.06, 0.15, 0.06, A.head, 0, 0.45, 0.1); bPart(g, 0.07, 0.07, 0.09, A.head, 0, 0.51, 0.14); bPart(g, 0.035, 0.03, 0.24, A.bill, 0, 0.48, 0.29); bPart(g, 0.03, 0.06, 0.18, A.pouch, 0, 0.45, 0.26); }
  return g;
}
function makeZopilote() {                                            // hunched and nose-up on its legs, the folded wings over the back, the bare head forward on a short neck
  const A = VOX.animals.zopilote, g = beastFrame('zopilote'), W = A.wing || A.body;
  legsOf(g, [[-0.03, 0.02, 1], [0.03, 0.02, -1]], 0.15, 0.025, A.legs);
  const j = joint(g, 0, 0.15, 0.02); j.rotation.x = -(A.tilt ?? 0.3);   // the body tilted up from the hips (a flat brick: studio QA)
  bPart(j, 0.12, 0.15, 0.2, A.body, 0, 0.15, -0.01);
  for (const x of [-0.07, 0.07]) bPart(j, 0.03, 0.15, 0.3, W, x, 0.16, -0.06);
  bPart(j, 0.17, 0.03, 0.28, W, 0, 0.175, -0.06);                   // the back across the folded wings
  bPart(j, 0.1, 0.03, 0.1, A.body, 0, 0.04, -0.21);                  // the tail, low behind
  bPart(j, 0.06, 0.05, 0.06, A.body, 0, 0.15, 0.1);                  // the ruff
  bPart(j, 0.035, 0.05, 0.035, A.head, 0, 0.19, 0.135); bPart(j, 0.05, 0.05, 0.07, A.head, 0, 0.22, 0.17); bPart(j, 0.03, 0.03, 0.04, A.beak, 0, 0.19, 0.22);
  return g;
}
function makeGuala() {
  const A = VOX.animals.guala, g = beastFrame('guala');
  bPart(g, 0.12, 0.1, 0.3, A.body, 0, 0, 0); bPart(g, 0.06, 0.06, 0.08, A.head, 0, 0.02, 0.18); bPart(g, 0.025, 0.025, 0.04, A.beak, 0, 0.0, 0.23); bPart(g, 0.1, 0.02, 0.1, A.body, 0, -0.01, -0.19);
  wingPair(g, A.span, 0.24, A.body, null, -0.01, A.edge);           // the silver trailing edge under the wing
  return g;
}
let brand = rng(1586);                                              // the animals' own draw: where they stand does not hang on how far the crowd has walked
function makeCart() {                                               // the ox-cart (concept_trades, plan E): a yoked pair of oxen, a pole, a cart with solid wheels (the colonial carreta's: Daniel's fix) loaded with barrels and sacks, the carter beside the lead ox with his goad; the front at +z
  const C = VOX.trades.cart, g = beastFrame('carreta'), U = g.userData;
  for (const x of [-0.2, 0.2]) {                                     // the oxen, side by side, to the carter's shoulder (concept_trades; studio QA: two thirds of him)
    const o = joint(g, x, 0, 0.5); o.scale.setScalar(C.ox_scale ?? 1.3);
    for (const [lx, lz, sg] of [[-0.07, 0.24, 1], [0.07, 0.24, -1], [-0.07, -0.24, -1], [0.07, -0.24, 1]]) { const j = joint(o, lx, 0.28, lz); bPart(j, 0.07, 0.28, 0.07, C.ox, 0, 0, 0); bPart(j, 0.075, 0.03, 0.075, C.hoof, 0, -0.25, 0); j.userData.s = sg; U.legs.push(j); }
    bPart(o, 0.24, 0.28, 0.66, C.ox, 0, 0.56, 0); bPart(o, 0.2, 0.06, 0.5, C.ox_light, 0, 0.3, 0); bPart(o, 0.12, 0.08, 0.1, C.ox_dark, 0, 0.62, 0.18);   // the body, a paler belly, the hump
    bPart(o, 0.16, 0.18, 0.2, C.ox, 0, 0.6, 0.43); bPart(o, 0.12, 0.08, 0.06, C.ox_light, 0, 0.5, 0.55);   // the head, out before the body (studio QA: sunk into it), and the muzzle
    for (const s of [-1, 1]) bPart(o, 0.04, 0.09, 0.03, C.horn, s * 0.09, 0.68, 0.4);
    bPart(o, 0.03, 0.22, 0.03, C.ox_dark, 0, 0.52, -0.34);            // the tail
  }
  bPart(g, 0.8, 0.07, 0.09, C.yoke, 0, 0.8, 0.9);                    // the yoke on both necks, and the pole rising from the cart to it (studio QA: it stopped short)
  { const pj = joint(g, 0, 0.44, -0.3); pj.rotation.x = -Math.atan2(0.3, 1.2); bPart(pj, 0.06, 0.06, 1.24, C.wood_dark, 0, 0.03, 0.62); }
  bPart(g, 0.72, 0.06, 0.95, C.wood, 0, 0.46, -0.78);                // the bed, its rails and posts
  for (const x of [-0.35, 0.35]) { bPart(g, 0.03, 0.04, 0.95, C.wood_dark, x, 0.72, -0.78); for (const z of [-0.36, -0.78, -1.2]) bPart(g, 0.04, 0.28, 0.04, C.wood_dark, x, 0.72, z); }
  U.wheels = [];
  for (const x of [-0.41, 0.41]) {                                   // solid wheels: a disc of planks, round enough in blocks, on an axle
    const w = joint(g, x, 0.27, -0.78); U.wheels.push(w);
    bPart(w, 0.07, 0.54, 0.38, C.wheel, 0, 0.27, 0); bPart(w, 0.07, 0.38, 0.54, C.wheel, 0, 0.19, 0); bPart(w, 0.072, 0.46, 0.46, C.wheel, 0, 0.23, 0); bPart(w, 0.1, 0.1, 0.1, C.hub, 0, 0.05, 0);
    bPart(w, 0.074, 0.05, 0.36, C.wood_dark, 0, 0.025, 0);           // a plank's seam, to see it turn
  }
  for (const [x, z] of [[-0.16, -0.52], [0.14, -0.52]]) { bPart(g, 0.24, 0.3, 0.24, C.barrel, x, 0.79, z); bPart(g, 0.25, 0.03, 0.25, C.hoop, x, 0.73, z); bPart(g, 0.25, 0.03, 0.25, C.hoop, x, 0.57, z); }
  for (const [x, z, y] of [[-0.15, -0.95, 0.66], [0.14, -0.98, 0.66], [0, -0.97, 0.8]]) { bPart(g, 0.26, 0.17, 0.3, C.sack, x, y, z); bPart(g, 0.06, 0.04, 0.06, C.cord, x, y + 0.02, z + 0.16); }
  const parts = U.parts, man = makePerson('carretero', 'carretero');   // the carter, beside the lead ox: his parts join the cart's
  man.position.set(0.55, 0, 0.7); man.userData.shL.rotation.x = man.userData.holdL ?? 0; g.add(man); parts.push(...man.userData.parts); partsOut = parts; U.man = man;
  return g;
}
let clutter = null, clutterFor = null;
function cluttered(c, r) {                                           // a walkable tile with something standing on it (a crate, a stall, cargo, a trunk): no animal there (studio QA: a dog jammed into a cargo stack)
  if (!clutter || (clutterFor !== boxesGen && !placing)) {           // made again when the boxes are whole again (keyed on the map's revision, it was read in the frames between the new map and its new boxes, and kept the old ones a whole turn)
    clutter = new Uint8Array(COLS * ROWS); clutterFor = boxesGen; const lim = (VOX.animals || {}).clutter_y ?? 0.06;
    for (const b of [...boxes, ...dynBoxes]) {                       // the still city and what sways: a tree's trunk and the crown over it (a crier under a crown was lost from above)
      if (b[4] <= lim) continue;
      const m = (VOX.animals || {}).clutter_margin ?? 0.05, c0 = Math.max(0, Math.floor(b[0] - (1 - m)) + 1), c1 = Math.min(COLS - 1, Math.ceil(b[3] - m) - 1), r0 = Math.max(0, Math.floor(b[2] - (1 - m)) + 1), r1 = Math.min(ROWS - 1, Math.ceil(b[5] - m) - 1);   // anything within the tile but its outer rim: a dog lying there reaches 0.3 from its middle
      if ((c1 - c0 + 1) * (r1 - r0 + 1) > 64) continue;              // a slab of ground or a whole block: the walk mask has it
      for (let rr = r0; rr <= r1; rr++) for (let cc = c0; cc <= c1; cc++) clutter[rr * COLS + cc] = 1;
    }
  }
  return clutter[r * COLS + c] === 1;
}
const clearWalk = (c, r) => c >= 0 && r >= 0 && c < COLS && r < ROWS && walk[r * COLS + c] && !cluttered(c, r);
function nearWalk(c, r, R) {                                         // a clear walkable tile within R of (c, r), or null
  for (let k = 0; k < 40; k++) { const cc = c + ((brand() * (2 * R + 1)) | 0) - R, rr = r + ((brand() * (2 * R + 1)) | 0) - R; if (clearWalk(cc, rr)) return [cc, rr]; }
  return null;
}
const openAround = (c, r, R) => { for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) if (!clearWalk(c + i, r + j)) return false; return true; };
let crowns = null, crownsFor = null;
function crowned(c, r, R) {                                         // a tree's crown (or a ship's rigging) within R tiles: one standing there is lost from the stream's height (studio QA of the trades: the crier under the ceiba)
  if (!crowns || (crownsFor !== boxesGen && !placing)) {
    crowns = new Uint8Array(COLS * ROWS); crownsFor = boxesGen;
    for (const b of dynBoxes) if (b[1] > 0.8) for (let rr = Math.max(0, Math.floor(b[2])); rr <= Math.min(ROWS - 1, Math.floor(b[5] - 1e-6)); rr++) for (let cc = Math.max(0, Math.floor(b[0])); cc <= Math.min(COLS - 1, Math.floor(b[3] - 1e-6)); cc++) crowns[rr * COLS + cc] = 1;
  }
  for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) { const c2 = c + i, r2 = r + j; if (c2 >= 0 && r2 >= 0 && c2 < COLS && r2 < ROWS && crowns[r2 * COLS + c2]) return true; }
  return false;
}
function nearest(c0, r0, R, ok) {                                    // the nearest tile, ring by ring, that passes ok: the same tile on every load
  for (let rad = 0; rad <= R; rad++) for (let j = -rad; j <= rad; j++) for (let i = -rad; i <= rad; i++) if (Math.max(Math.abs(i), Math.abs(j)) === rad && ok(c0 + i, r0 + j)) return [c0 + i, r0 + j];
  return null;
}
function cartWay(a, b, strict = true) {                                             // the cart's road: over clear tiles, off those beside a crate, a stall or a tree where it can (studio QA: its side went through a palm, its wheels over crates)
  const N = COLS * ROWS, dist = new Int32Array(N).fill(1 << 30), from = new Int32Array(N).fill(-1), s0 = a[1] * COLS + a[0], g0 = b[1] * COLS + b[0], q = [[s0]];
  dist[s0] = 0;
  for (let k = 0; k < q.length; k++) for (const i of q[k] || []) {
    if (dist[i] !== k) continue; if (i === g0) { k = q.length; break; }
    const c = i % COLS, r = (i / COLS) | 0;
    for (const [dc, dr] of DIRS4) { const nc = c + dc, nr = r + dr; if (!clearWalk(nc, nr)) continue; const op = openAround(nc, nr, 1); if (strict && !op && nr * COLS + nc !== g0) continue; const n = nr * COLS + nc, nd = k + (op ? 1 : 5); if (nd < dist[n]) { dist[n] = nd; from[n] = i; (q[nd] || (q[nd] = [])).push(n); } }   // open all round, a hard rule while a road exists (studio QA re-check: it threaded the pillory and the hoist)
  }
  if (from[g0] < 0) return strict ? cartWay(a, b, false) : [];
  const out = []; for (let i = g0; i >= 0; i = from[i]) out.push([i % COLS, (i / COLS) | 0]);
  return out.reverse();
}
function harbourWater() {                                            // the middle of the water by the dock, and its water tiles
  const A = VOX.animals, d = (MAP.landmarks || {}).dock, R = A.harbour_r || 16; if (!d) return null;
  const dc = d[0] * VS, dr = d[1] * VS, tiles = []; let sx = 0, sz = 0;
  for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) { const c = dc + i, r = dr + j; if (c >= 0 && r >= 0 && c < COLS && r < ROWS && tileAt(c, r) === T.WATER) { tiles.push([c, r]); sx += c; sz += r; } }
  return tiles.length ? { c: sx / tiles.length + 0.5, r: sz / tiles.length + 0.5, tiles } : null;
}
function animalKey() {                                              // what places the animals and would move them if it changed: the landmarks, the piers and the slaughterhouse, the harbour's water, the switches. Not the huts: one going up every turn of the 1586 layer moved every flock (a new hut leaves the hens where they are; one a building now stands on steps aside)
  const pick = (MAP.placements || []).filter(p => /^(muelle|matadero)/.test(p.sprite)).map(p => p.sprite + ':' + p.c + ',' + p.r + ',' + (p.w || 1) + ',' + (p.d || 1));
  const W = harbourWater();
  return JSON.stringify([MAP.landmarks || {}, pick, walkList.length > 0, animalsOn(), tradesOn(), W ? [W.tiles.length, Math.round(W.c), Math.round(W.r)] : null]);
}
function keepAnimals() {                                             // the map changed but not what the animals stand on: they stay where they are, and one a new building now stands on steps out to the nearest open tile (C3: making them all again was a frame of 150 to 400 ms at every turn of the 1586 layer, and every dog and hen jumped home)
  for (const b of beasts) {
    if (b.cart) { if (b.way.some(([c, r]) => !clearWalk(c, r))) return false; continue; }   // a building across the cart's road: all made again (rare)
    if (b.fly || b.still || b.with) continue;
    const c = Math.floor(b.x), r = Math.floor(b.z); if (clearWalk(c, r)) continue;
    const at = nearWalk(c, r, 4); if (!at) return false;
    b.x = at[0] + 0.5; b.z = at[1] + 0.5; b.path = []; if (b.home && !clearWalk(b.home[0], b.home[1])) b.home = at; b.g.position.set(b.x, b.y, b.z);
  }
  return true;
}
function spawnAnimals() {
  beasts = []; beastsFor = MAP.rev; beastsKey = animalKey(); brand = rng(1586);
  if (!VOX.animals || !walkList.length) return;
  const A = VOX.animals, P = MAP.placements || [], add = (g, b) => { b.g = g; b.salt = hash(b.kind + beasts.length); b.x = b.x ?? 0; b.z = b.z ?? 0; b.y = b.y || 0; b.path = []; b.wait = 0; b.moving = 0; beasts.push(b); return b; };
  const lm = MAP.landmarks || {};
  if (tradesOn() && VOX.trades && VOX.trades.cart && lm.dock && lm.market) {   // the ox-cart, between the quay and the market (a trade: ?animals=0 keeps it)
    const CG = VOX.trades.cart.ground || [1, 4], halt = (L, R) => nearest(Math.round(L[0] * VS), Math.round(L[1] * VS), R, (c, r) => CG.includes(tileAt(c, r)) && openAround(c, r, 2)) || nearest(Math.round(L[0] * VS), Math.round(L[1] * VS), R, (c, r) => CG.includes(tileAt(c, r)) && openAround(c, r, 1));   // room to turn round first   // a halt on a street or the quay (not the plaza's paving: Daniel's fix), open all round: the team is longer than a tile (studio QA)
    const q = halt(lm.dock, 10), m = halt(lm.market, 16), way = q && m ? cartWay(q, m) : [];   // no draw of the animals' own: the cart moved every animal (studio QA)
    if (way.length > 1) add(makeCart(), { kind: 'carreta', cart: true, x: q[0] + 0.5, z: q[1] + 0.5, ends: [q, m], way, leg: 1, speed: VOX.trades.cart.speed || 0.9 });
  }
  if (!animalsOn()) { for (const b of beasts) b.g.position.set(b.x, b.y, b.z); beastDirty = true; return; }
  const walker = (g, kind, at, D) => add(g, { kind, x: at[0] + 0.5, z: at[1] + 0.5, home: at, range: D.range || 3, speed: D.speed || 1 });
  for (let i = 0; i < A.dog.count; i++) {                            // dogs, over the streets
    const L = Object.values(MAP.landmarks || {}), m = L.length ? L[i % L.length] : null, idx = walkList[hash('dog' + i) % walkList.length];   // about the places people gather: the market, the plaza, the quay
    const at = (m && nearWalk(m[0] * VS, m[1] * VS, A.dog.about || 12)) || [idx % COLS, (idx / COLS) | 0], lying = i < A.dog.lying;
    const coat = A.dog.coats[lying ? 0 : i % A.dog.coats.length], b = walker(makeDog(coat, lying), 'dog', at, A.dog); b.still = lying; b.coat = coat; b.g.rotation.y = (hash('dr' + i) % 628) / 100;
  }
  const huts = P.filter(p => /^(bohio|rancho|choza)/.test(p.sprite) && (!p.stage || p.stage === 'descuidada'));
  const yardBy = p => nearWalk(p.c + ((p.w || 1) >> 1), p.r + ((p.d || 1) >> 1), A.chicken.yard || 5);
  for (let i = 0; i < A.chicken.flocks && huts.length; i++) {        // a rooster, hens and chicks in a yard by a hut
    let at = null; for (let t = 0; t < 4 && !at; t++) at = yardBy(huts[hash('hut' + i + ':' + t) % huts.length]); if (!at) continue;   // the next hut if this one has no yard
    const [h0, h1] = A.chicken.hens, [c0, c1] = A.chicken.chicks, nh = h0 + hash('nh' + i) % (h1 - h0 + 1), nc = c0 + hash('nc' + i) % (c1 - c0 + 1);
    const flock = [makeHen(true)]; for (let k = 0; k < nh; k++) flock.push(makeHen(false)); for (let k = 0; k < nc; k++) flock.push(makeChick());
    flock.forEach((g, k) => { const b = walker(g, g.userData.kind, at, A.chicken); b.x += ((k % 3) - 1) * 0.3; b.z += (((k / 3) | 0) - 0.5) * 0.3; b.day = true; b.peck = true; b.hop = 0.35; if (g.userData.kind === 'chick') b.range = 1; });   // the chicks keep close
  }
  for (let i = 0; i < A.pig.count && huts.length; i++) { let at = null; for (let t = 0; t < 4 && !at; t++) at = yardBy(huts[hash('pig' + i + ':' + t) % huts.length]); if (at) walker(makePig(), 'pig', at, A.pig); }
  for (const a of actors.values()) if (a.kind === 'aguador' && !a.house && beasts.filter(b => b.kind === 'donkey').length < A.donkey.most) add(makeDonkey(), { kind: 'donkey', with: a, x: a.x, z: a.z - A.donkey.behind });   // a donkey behind each water carrier
  const W = harbourWater(), piers = P.filter(p => /^muelle/.test(p.sprite));
  const perch = (p, k, high) => {                                    // a spot on a building's top: on a pier the bare deck (the lowest of a few tries, not a crate), on a roof the ridge
    let best = null;
    for (let n = 0; n < 12; n++) {
      const x = p.c + 0.3 + ((hash('px' + k + n) % 100) / 100) * Math.max(0.1, (p.w || 1) - 0.6), z = p.r + 0.3 + ((hash('pz' + k + n) % 100) / 100) * Math.max(0.1, (p.d || 1) - 0.6), y = standsAt(x, z);
      if (high) { best = [x, y, z]; break; }
      const flat = [[0.18, 0], [-0.18, 0], [0, 0.18], [0, -0.18]].every(([dx, dz]) => Math.abs(standsAt(x + dx, z + dz) - y) < 0.02);   // the bare deck all round, not against a crate (studio QA)
      if (flat && (!best || y < best[1])) best = [x, y, z];
    }
    if (!best && !high) { const x = p.c + (p.w || 1) / 2, z = p.r + (p.d || 1) / 2; best = [x, standsAt(x, z), z]; }
    return best;
  };
  const flyer = (g, kind, D, centre, k, extra) => { const [h0, h1] = D.height, [r0, r1] = D.radius; return add(g, Object.assign({ kind, fly: true, day: true, cx: centre[0], cz: centre[1], rad: r0 + (hash(kind + 'r' + k) % 100) / 100 * (r1 - r0), alt: h0 + (hash(kind + 'h' + k) % 100) / 100 * (h1 - h0), ph: (hash(kind + 'p' + k) % 628) / 100, dir: hash(kind + 'd' + k) % 2 ? 1 : -1, speed: D.speed }, extra || {})); };
  const overWater = (D, k, out = 0) => {                             // a circle wholly over the water, out to its widest bird: low birds never cross a roof
    const [r0, r1] = D.radius, rad = r0 + (hash('wr' + k) % 100) / 100 * (r1 - r0), wet = (x, z) => { const c = Math.floor(x), r = Math.floor(z); return c >= 0 && r >= 0 && c < COLS && r < ROWS && tileAt(c, r) === T.WATER; };
    for (let n = 0; n < 60; n++) { const [c, r] = W.tiles[(brand() * W.tiles.length) | 0], x = c + 0.5, z = r + 0.5; let ok = true; for (let q = 0; q < 16 && ok; q++) for (const rr of [rad, rad + out]) ok = ok && wet(x + Math.cos(q * Math.PI / 8) * rr, z + Math.sin(q * Math.PI / 8) * rr); if (ok) return [x, z, rad]; }
    return null;
  };
  if (W) {
    for (let k = 0; k < A.gull.flying; k++) { const o = overWater(A.gull, 'g' + k); if (o) flyer(makeGull(true), 'gull', A.gull, o, k, { flap: 1, rad: o[2] }); }
    const o = overWater(A.pelican, 'p', (A.pelican.flying - 1) * (A.pelican.aside || 0.5) + 0.8);
    if (o) for (let k = 0; k < A.pelican.flying; k++) flyer(makePelican(true), 'pelican', A.pelican, o, 0, { ph: -k * (A.pelican.apart || 1.1) / o[2], alt: A.pelican.height[0] + k * 0.1, flap: 0.4, rad: o[2] + k * (A.pelican.aside || 0.5) });   // in echelon, each a tile behind and half a tile out from the one ahead, low over the water
  }
  piers.forEach((p, i) => { if (i < A.gull.standing) { const [x, y, z] = perch(p, 'g' + i); add(makeGull(false), { kind: 'gull', x, y, z, still: true, day: true }); } });
  piers.slice().reverse().forEach((p, i) => { if (i < A.pelican.standing) { const [x, y, z] = perch(p, 'p' + i); add(makePelican(false), { kind: 'pelican', x, y, z, still: true, day: true }); } });
  for (const b of beasts) if (b.still && b.kind !== 'dog') b.g.rotation.y = (b.salt % 628) / 100;   // perched birds look every way
  const slaughter = P.find(p => /^matadero/.test(p.sprite));
  if (slaughter) {
    for (let k = 0; k < A.zopilote.roof; k++) { const [x, y, z] = perch(slaughter, 'z' + k, true); add(makeZopilote(), { kind: 'zopilote', x, y, z, still: true, day: true }); }
    for (let k = 0; k < A.zopilote.ground; k++) { const at = nearWalk(slaughter.c + (slaughter.w >> 1), slaughter.r + (slaughter.d >> 1), 4); if (at) { const b = walker(makeZopilote(), 'zopilote', at, A.zopilote); b.day = true; b.hop = 0.6; } }
    for (let k = 0; k < A.guala.count; k++) flyer(makeGuala(), 'guala', A.guala, [slaughter.c + slaughter.w / 2, slaughter.r + slaughter.d / 2], k, { soar: true });
  }
  for (const b of beasts) b.g.position.set(b.x, b.y, b.z);
  beastDirty = true;
}
let beastDirty = true, bBlobs = null;
const bScale = new THREE.Vector3();
function beastBlobs() {                                              // with the sun's shadow drawn once, each animal a soft patch under it, as the people (studio QA: the donkey looked laid onto the grass)
  const S = (VOX.light.shadows || {}).blob || {}, B = VOX.animals.blob || {};
  if (!bBlobs || bBlobs.instanceMatrix.count < beasts.length) {
    if (bBlobs) { scene.remove(bBlobs); bBlobs.geometry.dispose(); bBlobs.material.map.dispose(); bBlobs.material.dispose(); }
    const g = new THREE.PlaneGeometry(1, 1); g.rotateX(-Math.PI / 2);
    const cv = document.createElement('canvas'); cv.width = cv.height = 64;
    const cx = cv.getContext('2d'), fade = cx.createRadialGradient(32, 32, 32 * (S.core == null ? 0.35 : S.core), 32, 32, 32);
    fade.addColorStop(0, 'rgba(255,255,255,1)'); fade.addColorStop(1, 'rgba(255,255,255,0)'); cx.fillStyle = fade; cx.fillRect(0, 0, 64, 64);
    bBlobs = new THREE.InstancedMesh(g, new THREE.MeshBasicMaterial({ color: S.color || '#22323c', map: new THREE.CanvasTexture(cv), transparent: true, opacity: S.opacity == null ? 0.4 : S.opacity, depthWrite: false }), beasts.length + 16);
    bBlobs.frustumCulled = false; bBlobs.renderOrder = 1; scene.add(bBlobs);
  }
  let i = 0;
  for (const b of beasts) {
    const k = b.fly ? (B.flying || 0.6) * (B[b.kind] || 0.5) : (B[b.kind] || 0.3), y = b.fly ? (B.water_y ?? 0.03) : b.y + 0.02;   // a flying bird's patch smaller and fainter, on the water under it
    if (Array.isArray(B[b.kind])) bScale.set(B[b.kind][0], 1, B[b.kind][1]); else bScale.set(k * (b.kind === 'donkey' || b.kind === 'dog' || b.kind === 'pig' ? 0.6 : 1), 1, k); blobM.makeRotationY(b.g.rotation.y).scale(bScale).setPosition(b.x, b.hidden ? -50 : y, b.z); bBlobs.setMatrixAt(i++, blobM);   // a long beast's patch long, along his body
  }
  bBlobs.count = i; bBlobs.instanceMatrix.needsUpdate = true;
}
function cartStep(b, dt, now) {                                     // the ox-cart: to the other end along the streets, a halt there, and back
  const C = VOX.trades.cart;
  if (!b.path.length) {
    if (now < b.wait || b.out) return false;                         // out of hours it stays at its halt, and goes in there
    const fw = b.leg === 1, w = fw ? b.way : [...b.way].reverse(); b.leg = 1 - b.leg;
    b.path = w.slice(1).map(([c, r]) => [c + 0.5, r + 0.5]);
  }
  const [tx, tz] = b.path[0], dx = tx - b.x, dz = tz - b.z, d = Math.hypot(dx, dz);
  let r = Math.atan2(dx, dz) - b.g.rotation.y; r = Math.atan2(Math.sin(r), Math.cos(r));
  if (Math.abs(r) > 1.2 && d > 1e-4) {                               // the way lies behind: the team walks round in a tight arc (studio QA: it spun on the spot)
    const ry = b.g.rotation.y, fx = Math.sin(ry), fz = Math.cos(ry), ok = k => clearWalk(Math.floor(b.x + fx * k), Math.floor(b.z + fz * k));
    const s = (C.speed || 0.9) * 0.4 * dt * (ok(1.5) ? 1 : ok(-1.6) ? -1 : 0); b.x += fx * s; b.z += fz * s; b.g.rotation.y += Math.sign(r) * Math.min(Math.abs(r), 1.5 * dt); b.roll = (b.roll || 0) + s / 0.27; return true;   // ground ahead taken: it backs round, a turn in three (studio QA re-check: the oxen over the water)
  }
  const s = (C.speed || 0.9) * dt;
  if (d <= s) { b.x = tx; b.z = tz; b.path.shift(); if (!b.path.length) b.wait = now + (C.dwell || 25) * 1000; } else { b.x += dx / d * s; b.z += dz / d * s; }
  if (d > 1e-4) b.g.rotation.y += r * Math.min(1, dt * 3);          // the team turns through a corner
  b.roll = (b.roll || 0) + Math.min(d, s) / 0.27;                    // the wheels turn with the ground covered
  return true;
}
function stepBeast(b, dt, now) {                                     // one walker: a tile at a time to a walkable neighbour, near home; a pause between
  if (!b.path.length && now >= b.wait) {
    const c = Math.floor(b.x), r = Math.floor(b.z), opts = [];
    for (const [dc, dr] of DIRS4) { const nc = c + dc, nr = r + dr; if (nc >= 0 && nr >= 0 && nc < COLS && nr < ROWS && clearWalk(nc, nr) && Math.abs(nc - b.home[0]) + Math.abs(nr - b.home[1]) <= b.range) opts.push([nc, nr]); }
    if (opts.length) { const q = opts[(brand() * opts.length) | 0], f = b.hop || 1; b.path = [[b.x + (q[0] + 0.5 - b.x) * f + (brand() - 0.5) * 0.3, b.z + (q[1] + 0.5 - b.z) * f + (brand() - 0.5) * 0.3]]; }
    b.wait = now + 800 + brand() * (b.peck ? 2500 : 4000);   // the animals' own draw: the crowd's walks do not hang on them
  }
  let moving = false;
  if (b.path.length) {
    const [tx, tz] = b.path[0], dx = tx - b.x, dz = tz - b.z, d = Math.hypot(dx, dz), s = b.speed * dt;
    if (d <= s) { b.x = tx; b.z = tz; b.path.shift(); } else { b.x += dx / d * s; b.z += dz / d * s; }
    if (d > 1e-4) b.g.rotation.y = Math.atan2(dx, dz);
    moving = true;
  }
  return moving;
}
let jMoved = false;                                                 // a joint of this animal turned this frame (C3: every joint was set every frame, in view or not, each set working out its turn again)
const jx = (o, v) => { if (o.rotation.x !== v) { o.rotation.x = v; jMoved = true; } }, jz = (o, v) => { if (o.rotation.z !== v) { o.rotation.z = v; jMoved = true; } }, jy = (o, v) => { if (o.rotation.y !== v) { o.rotation.y = v; jMoved = true; } };
function updateAnimals(dt, now, MOVE) {
  if (!MAP || !walk || (beastsFor === null && !animalsOn() && !tradesOn())) return;
  if (beastsFor !== MAP.rev && !placing) { if (beastsKey !== null && animalKey() === beastsKey && keepAnimals()) beastsFor = MAP.rev; else spawnAnimals(); }   // made again only when what they stand on changed
  if (!beasts.length) return;
  const A = VOX.animals, [n0, n1] = A.night || [0.06, 0.84], sp = A.spread || [0.05, 0.3], rIn = A.rain_in ?? 0.5, t = now / 1000;
  for (const b of beasts) {
    const g = b.g, U = g.userData, o1 = (b.salt % 100) / 100, o2 = ((b.salt >> 7) % 100) / 100;   // each goes in at its own moment, not sixty in one frame (studio QA)
    const night = FX && (DAYP < n0 + o1 * sp[0] || DAYP > n1 + o1 * sp[0]), wet = rIn + o2 * sp[1];
    b.hidden = (b.day && night) || (b.fly && FX && RAIN > wet);
    b.climb = b.fly && FX ? Math.max(0, Math.min(1, (RAIN - wet + 0.15) / 0.15)) : 0;   // a squall coming: the birds climb away before they are gone
    if (b.with) {                                                    // the donkey: at his water carrier's heels, in when he is in
      const a = b.with; b.hidden = !!(a.in || a.home3);
      const fx = Math.sin(a.g.rotation.y), fz = Math.cos(a.g.rotation.y), tx = a.x - fx * A.donkey.behind, tz = a.z - fz * A.donkey.behind, dx = tx - b.x, dz = tz - b.z, d = Math.hypot(dx, dz);
      if (d > 3) { b.x = tx; b.z = tz; } else if (d > 0.05) { const s = Math.min(d, 1.4 * dt * Math.max(1, d)); b.x += dx / d * s; b.z += dz / d * s; g.rotation.y = Math.atan2(dx, dz); }
      const mx = b.x - a.x, mz = b.z - a.z, md = Math.hypot(mx, mz), near = A.donkey.clear || 0.8;
      if (md < near && md > 1e-4) { b.x = a.x + mx / md * near; b.z = a.z + mz / md * near; }   // round his man, never through him (studio QA)
      if (d <= 0.08) { let r = a.g.rotation.y - g.rotation.y; r = Math.atan2(Math.sin(r), Math.cos(r)); g.rotation.y += r * Math.min(1, dt * 3); }   // stopped, he turns the way his man faces
      b.moving += ((d > 0.08 ? 1 : 0) - b.moving) * Math.min(1, dt * 6);
    } else if (b.fly) {                                              // round and round: the gulls flap and glide, the pelicans beat slowly, the gualas soar with their wings raised
      const w = b.speed / b.rad * b.dir, a = b.ph + t * w, x = b.cx + Math.cos(a) * b.rad, z = b.cz + Math.sin(a) * b.rad;
      let floor = 0;                                                 // over a ship or a boat: up and over her masts (studio QA: gulls flew through rigging)
      for (const s of boats) { const M = s.M, top = M.top ?? (M.top = M.boxes.reduce((m, q) => Math.max(m, q[4]), 0)), r = (M.L || 1) / 2 + 1; if (Math.abs(s.x - x) < r && Math.abs(s.y - z) < r) floor = Math.max(floor, top + 0.6); }
      b.lift = (b.lift || 0) + (Math.max(0, floor - b.alt + 0.25) - (b.lift || 0)) * Math.min(1, dt * 2.5);
      b.x = x; b.z = z; b.y = b.alt + b.lift + b.climb * 6 + Math.sin(t * 0.7 + b.ph) * 0.25;
      g.rotation.set(0, Math.atan2(-Math.sin(a) * b.dir, Math.cos(a) * b.dir), -b.dir * (b.soar ? 0.25 : 0.15));
      const beat = b.soar ? Math.sin(t * 0.8 + b.ph) * 0.05 : (Math.sin(t * 5 * (b.flap || 1) + b.ph) > -0.2 ? Math.sin(t * 9 * (b.flap || 1) + b.ph) * 0.5 : 0);   // a gull flaps a while, then glides
      const [ci, co] = b.soar ? [0.3, -0.02] : b.kind === 'pelican' ? [0.12, -0.16] : [0.25, -0.3];   // the crank held while gliding: arm up, hand down; a vulture's wings in a shallow V
      b.arm = ci + beat; b.hand = co + beat * 0.6;
    } else if (b.cart) {                                             // the trades' hours, not the animals': in only at a halt, never mid-street (studio QA)
      const [h0, h1] = VOX.trades.hours || [0.08, 0.72]; b.out = FX && !(DAYP > h0 && DAYP < h1); b.hidden = b.out && !b.path.length;
      if (MOVE) b.moving += ((cartStep(b, dt, now) ? 1 : 0) - b.moving) * Math.min(1, dt * 6);
    } else if (b.still && b.kind === 'dog' && MOVE && (b.near = (b.near || 0) + dt) > 0.3) {   // a lying dog gets up and trots off when someone comes by (studio QA: people walked through him)
      b.near = 0; const R = A.dog.wake || 0.7;
      for (const a of actors.values()) if (!a.in && Math.abs(a.x - b.x) < R && Math.abs(a.z - b.z) < R) { const ry = g.rotation.y; b.g = makeDog(b.coat, false); b.g.rotation.y = ry; b.g.position.set(b.x, b.y, b.z); b.still = false; b.wait = 0; beastDirty = true; break; }
    } else if (!b.still && MOVE) {
      b.moving += ((stepBeast(b, dt, now) ? 1 : 0) - b.moving) * Math.min(1, dt * 8);
    }
    if (b.moving < 1e-3) b.moving = 0;                               // come to rest: the legs still, not an endless ease toward still
    const G = b.g, V = G.userData;                                   // (a lying dog that got up is a new figure)
    G.position.set(b.x, b.y, b.z);
    b.none = b.hidden || !figSeen(G);                                // in, or out of view: not posed, not drawn
    jMoved = G !== b.was || G.position.x !== b.px || G.position.y !== b.py || G.position.z !== b.pz || G.rotation.x !== b.rx || G.rotation.y !== b.ry || G.rotation.z !== b.rz;
    if (b.none) continue;
    if (b.fly) for (const j of V.wings || []) { jz(j, j.userData.s * b.arm); jz(j.userData.hand, j.userData.s * b.hand); }
    if (b.cart) { for (const w of V.wheels) jx(w, b.roll || 0); const m = V.man.userData, sw = Math.sin(t * 6 + b.salt) * 0.6 * b.moving; jx(m.hipL, sw); jx(m.hipR, -sw); jx(m.shR, -sw * 0.6); }
    if (V.legs.length) { const sw = Math.sin(t * 9 * (b.speed || 1) + b.salt) * 0.6 * b.moving; for (const j of V.legs) jx(j, sw * j.userData.s); }
    if (V.neck) jx(V.neck, b.moving > 0.3 ? 0 : (Math.sin(t * 2.3 + b.salt) > 0.6 ? 1.0 : 0));   // standing, a hen pecks now and then
    if (V.tail && b.kind === 'dog' && !b.still) jy(V.tail, Math.sin(t * 8 + b.salt) * 0.4);
    b.changed = jMoved;
  }
  let n = 0; for (const b of beasts) n += b.g.userData.parts.length;
  if (!beastMesh || beastMesh.instanceMatrix.count < n) {
    if (beastMesh) { scene.remove(beastMesh); beastMesh.geometry.dispose(); beastMesh.material.dispose(); }
    const geo = new THREE.BoxGeometry(1, 1, 1); geo.translate(0, -0.5, 0);
    beastMesh = new THREE.InstancedMesh(geo, clouded(new THREE.MeshLambertMaterial()), Math.max(512, n + 64));
    beastMesh.frustumCulled = false; beastMesh.castShadow = !SHADOW_ONCE; beastMesh.receiveShadow = true; scene.add(beastMesh); beastDirty = true;
  }
  let i = 0;
  for (const b of beasts) {
    const G = b.g, parts = G.userData.parts, none = b.none;           // in, or out of view: no size, no joints worked out
    if (!beastDirty && b.at === i && (none ? !b.drawn : b.drawn && !b.changed)) { i += parts.length; continue; }   // as it was in its last frame: its boxes stand (C3: a lying dog, a perched bird, a hen between steps)
    b.at = i; b.drawn = !none; b.was = G; b.px = G.position.x; b.py = G.position.y; b.pz = G.position.z; b.rx = G.rotation.x; b.ry = G.rotation.y; b.rz = G.rotation.z;
    if (!none) G.updateMatrixWorld(true);
    for (const p of parts) {
      if (beastDirty) { pCol.set(p.userData.colour); beastMesh.setColorAt(i, pCol); }
      if (none) beastMesh.setMatrixAt(i++, ZERO4); else { pMat.copy(p.matrixWorld).scale(p.userData.size); beastMesh.setMatrixAt(i++, pMat); }
    }
  }
  beastMesh.count = i; beastMesh.instanceMatrix.needsUpdate = true;
  if (SHADOW_ONCE) beastBlobs();
  if (beastDirty && beastMesh.instanceColor) { beastMesh.instanceColor.needsUpdate = true; beastDirty = false; }
  if (document.body.dataset.animals !== String(beasts.length)) document.body.dataset.animals = String(beasts.length);
}
if (Q.get('probe') === '1') window.__animals = () => beasts.map(b => ({ kind: b.kind, x: +b.x.toFixed(2), y: +b.y.toFixed(2), z: +b.z.toFixed(2), hidden: !!b.hidden, fly: !!b.fly, still: !!b.still, way: b.way ? b.way.map(([c, r]) => c + ',' + r).join(' ') : undefined }));   // for QA: where every animal is
if (Q.get('probe') === '1') window.__look = (c, r, d, y = 0) => { look(c, r, d); controls.target.y += y; camera.position.y += y; controls.update(); };   // for QA: the eye on one spot without a reload

/* Trades (docs/view/VISTA_PLAN.md, E; studio/voxels.json 'trades', from concept_trades, approved with fixes, Daniel,
   2026-12-21). People of the line-up at work, actors like the crowd but never of it (no door, no stroll): a keeper
   behind the counter of each working stall, by its kind, who now and then raises an arm to call out, the cloth seller
   measuring along his rod; the town crier walking from stop to stop ('crier.stops', landmarks), reading his paper at
   each while his drummer beats beside him; at the quay edge the fisherman with his net, facing the water, and the fish
   seller at his board, holding a fish up by the tail; women with cassava bread on their heads walking the market and
   the plaza. Out of market hours they are in, each at its own moment. The ox-cart is in the animals' layer. */
const tradesOn = () => Q.get('trades') !== '0' && !SHEET && !ROOM_Q && !(SHOT && Q.get('trades') !== '1');
let trades = [], tradesFor = null, tradesKey = null, trand = Math.random;
function tradeKey() {                                                // what places the trades: the working stalls, the landmarks (the crier's stops, the bread women's rounds), the quay's water, the switch
  const st = (MAP.placements || []).filter(p => /^puesto_/.test(p.sprite)).map(p => p.sprite + ':' + p.c + ',' + p.r + ',' + (p.w || 1) + ',' + (p.d || 1) + ':' + (p.stage || ''));
  const W = harbourWater();
  return JSON.stringify([MAP.landmarks || {}, st, walkList.length > 0, tradesOn(), W ? [W.tiles.length, Math.round(W.c), Math.round(W.r)] : null]);
}
function keepTrades() {                                              // the map changed but not what places the trades: they keep their places and their walks (C3: made again at every turn of the 1586 layer, 11 to 38 ms a turn, and the crier and the bread women went back to their first spots); one a building now stands on steps aside
  for (const a of trades) {
    const c = Math.floor(a.x), r = Math.floor(a.z); if (walk[r * COLS + c]) continue;
    const at = nearWalk(c, r, 4); if (!at) return false;
    a.x = at[0] + 0.5; a.z = at[1] + 0.5; a.g.position.set(a.x, 0, a.z); if (a.path) a.path = [];
  }
  return true;
}
function tradeActor(name, kind, x, z, face, role) {
  const a = makeActor(name, kind, [Math.floor(x), Math.floor(z)], false);
  a.x = x; a.z = z; a.g.position.set(x, 0, z); a.g.rotation.y = face; a.trade = role; a.wait = Infinity; a.next = 0;
  trades.push(a); return a;
}
function quayEdge(from, R, salt) {                                  // clear quay tiles within R of the dock with water beside them, and which way the water lies
  const out = [];
  for (let j = -R; j <= R; j++) for (let i = -R; i <= R; i++) {
    const c = from[0] + i, r = from[1] + j; if (!clearWalk(c, r)) continue;
    for (const [dc, dr] of DIRS4) if (c + dc >= 0 && r + dr >= 0 && c + dc < COLS && r + dr < ROWS && tileAt(c + dc, r + dr) === T.WATER) { out.push([c, r, Math.atan2(dc, dr)]); break; }
  }
  out.sort((a, b) => hash(salt + a[0] + ',' + a[1]) - hash(salt + b[0] + ',' + b[1]));
  return out;
}
function spawnTrades() {
  for (const a of trades) actors.delete(a.name);
  trades = []; tradesFor = MAP.rev; tradesKey = tradeKey(); peopleDirty = true;
  const TR = VOX.trades; if (!tradesOn() || !TR || !walkList.length) return;
  const P = MAP.placements || [], lm = MAP.landmarks || {}, B = VOX.scale.block, e = 0.12, t = B * 0.3;
  let n = 0; trand = rng(1600);                                      // the trades' own draw (studio QA: the crowd's moved them)
  const St = TR.stand || {}, keep = [];
  for (const p of P) {                                               // a keeper at each working stall, at one end of the counter (the counter is on the stall's +z side: buildStall), turned along it, hands on it
    const m = /^puesto_([a-z]+)/.exec(p.sprite); if (!m || (p.stage && p.stage !== 'descuidada')) continue;
    const list = (TR.stalls || {})[m[1]]; if (!list || !list.length || keep.length >= (TR.stall_most ?? 30)) continue;   // María's stall is hers (a notable); a kind with no keeper listed has none
    const hs = hash(p.sprite + p.c + ',' + p.r), kind = list[hs % list.length], first = (hs >>> 4) % 2 ? 1 : -1, z = p.r + p.d - e - (St.back_from_front ?? 0.21);
    keep.push({ kind, z, cands: [first, -first].map(sd => ({ sd, x: sd > 0 ? p.c + p.w - e + (St.out ?? 0.22) : p.c + e - (St.out ?? 0.22), face: -sd * (Math.PI / 2 - (St.turn ?? 0.45)) })) });
  }
  for (const k of keep) for (const c of k.cands) c.ok = !!walk[Math.floor(k.z) * COLS + Math.floor(c.x)];
  for (const b of boxes) {                                           // anything standing where the keeper would: that end is taken (studio QA: the portal seller stood in a stack of barrels)
    if (b[4] <= 0.06 || b[1] > 0.85 || (b[3] - b[0]) * (b[5] - b[2]) > 16) continue;
    for (const k of keep) if (b[2] < k.z + 0.12 && b[5] > k.z - 0.12) for (const c of k.cands) if (c.ok && b[0] < c.x + 0.14 && b[3] > c.x - 0.14) c.ok = false;
  }
  for (const k of keep) { const c = k.cands.find(q => q.ok); if (!c) continue; const a = tradeActor('⚒' + n++, k.kind, c.x, k.z, c.face, k.kind === 'panero' ? 'measure' : 'call'), pv = a.g.userData.rodPivot; if (pv) pv.rotation.y = -c.sd * Math.PI / 2 - c.face; }   // the rod and cloth along the counter, whichever way he is turned   // both ends taken: no keeper there
  const taken = new Set(), free = (c, r) => !taken.has(c + ',' + r), take = q => { if (q) taken.add(q[0] + ',' + q[1]); return q; };   // never two trades on one tile (studio QA: the crier and a bread woman were one figure)
  const stop = k => {                                                // a landmark's nearest open tile: ground clear round it, no crown near (studio QA: the crier and drummer under the ceiba)
    if (!lm[k]) return null; const c0 = Math.round(lm[k][0] * VS), r0 = Math.round(lm[k][1] * VS);
    return nearest(c0, r0, 14, (c, r) => free(c, r) && openAround(c, r, 1) && !crowned(c, r, 2)) || nearest(c0, r0, 14, (c, r) => free(c, r) && clearWalk(c, r));
  };
  const C = TR.crier || {}, stops = (C.stops || []).map(stop).filter(Boolean); take(stops[0]);
  if (stops.length) {                                                // the crier and his drummer
    const cr = tradeActor('⚒pregonero', 'pregonero', stops[0][0] + 0.5, stops[0][1] + 0.5, 0, 'crier'); cr.stops = stops; cr.leg = 0; cr.speed = C.speed || 1.3; cr.trail = [[cr.x, cr.z]];
    cr.wait = performance.now() + (C.dwell || 18) * 1000; if (stops.length > 1) { cr.leg = 1; cr.plan.push({ to: stops[1], dwell: (C.dwell || 18) * 1000 }); }   // he reads first where he stands; a plan always waiting, so he never strolls
    const ds = take(nearest(stops[0][0], stops[0][1], 3, (c, r) => free(c, r) && clearWalk(c, r) && !crowned(c, r, 0)) || stops[0]);   // his drummer on a clear tile at his side
    const dr = tradeActor('⚒tambor', 'tambor', ds[0] + 0.5, ds[1] + 0.5, 0, 'drum'); dr.lead = cr;
  }
  if (lm.dock) {                                                     // the fisherman faces the water; the fish seller stands with his back to it, his board to the street
    const Q2 = quayEdge([Math.round(lm.dock[0] * VS), Math.round(lm.dock[1] * VS)], (TR.quay || {}).from_dock || 14, 'quay');
    if (Q2[0]) tradeActor('⚒pescador', 'pescador', Q2[0][0] + 0.5, Q2[0][1] + 0.5, Q2[0][2], 'fisher');
    const far = Q2.find(q => Math.abs(q[0] - Q2[0][0]) + Math.abs(q[1] - Q2[0][1]) >= 4);
    if (far) tradeActor('⚒pescadero', 'pescadero', far[0] + 0.5, far[1] + 0.5, far[2] + Math.PI, 'fish');
  }
  const Bd = TR.bread || {}, BG = Bd.ground || [1], street = (c, r) => BG.includes(tileAt(c, r)) && clearWalk(c, r) && !crowned(c, r, 1);   // the back row works the streets, not the plaza's paving (Daniel's fix; studio QA)
  const round = ['market', 'plaza'].filter(k => lm[k]).map(k => [Math.round(lm[k][0] * VS), Math.round(lm[k][1] * VS)]);
  for (let k = 0; k < (Bd.count || 0) && round.length; k++) {        // cassava bread, carried about the streets round the market and the plaza
    const c = round[k % round.length], at = take(nearest(c[0], c[1], 16, (c2, r2) => free(c2, r2) && street(c2, r2) && openAround(c2, r2, 1)) || nearest(c[0], c[1], 16, (c2, r2) => free(c2, r2) && street(c2, r2))); if (!at) continue;   // a wide street first: a lane between roofs hides her from the stream's height
    const a = tradeActor('⚒casabera' + k, 'casabera', at[0] + 0.5, at[1] + 0.5, 0, 'bread'); a.round = round; a.street = street; a.speed = Bd.speed || 1; a.wait = performance.now() + 2000 * k;
  }
}
function updateTrades(now, dt, MOVE) {
  if (!MAP || !walk || (tradesFor === null && !tradesOn())) return;
  if (tradesFor !== MAP.rev && !placing) { if (tradesKey !== null && tradeKey() === tradesKey && keepTrades()) tradesFor = MAP.rev; else spawnTrades(); }   // made again only when what places them changed
  if (!trades.length) return;
  const TR = VOX.trades, [h0, h1] = TR.hours || [0.08, 0.72], sp = TR.spread ?? 0.04, Cl = TR.call || {}, t = now / 1000;
  for (const a of trades) {
    const o = (a.salt % 100) / 100 * sp, U = a.g.userData;
    a.home3 = a.lead ? a.lead.home3 : FX && !(DAYP > h0 + o && DAYP < h1 - o);   // out only in market hours, each going in at its own moment; the drummer with his crier
    if (a.home3) continue;
    if (a.trade === 'call') {                                        // hands on the counter; now and then an arm raised high to call out
      if (now >= a.next) { a.callTo = now + (Cl.hold || 1.6) * 1000; a.next = a.callTo + ((Cl.every || [5, 12])[0] + trand() * ((Cl.every || [5, 12])[1] - (Cl.every || [5, 12])[0])) * 1000; }
      const up = now < a.callTo; U.shL.rotation.x = -0.9; U.shR.rotation.x = up ? -2.8 + Math.sin(t * 9 + a.salt) * 0.15 : -0.9;
    } else if (a.trade === 'measure') {                              // the rod drawn along the cloth, back and forth
      const m = Math.sin(t * 1.4 + a.salt); U.shL.rotation.x = -1.2 + m * 0.12; U.shR.rotation.x = -1.2 - m * 0.12; if (U.rod) U.rod.position.z = U.rodZ + m * 0.06;
    } else if (a.trade === 'crier') {                                // from stop to stop; at each, the paper held up to read
      if (MOVE && !a.path.length && !a.plan.length) { a.leg = (a.leg + 1) % a.stops.length; a.plan.push({ to: a.stops[a.leg], dwell: (TR.crier.dwell || 18) * 1000 }); }
      const reading = !a.path.length && (now < a.wait || !MOVE);     // held still (move=0), he reads on
      if (reading && !a.wasReading && MOVE && AMB && FX && Ambience.state() === 'on') Ambience.crier();   // he begins to read: his drummer's roll, in the ambience's next quiet, if he is near enough to hear
      a.wasReading = reading;
      if (U.paper) U.paper.scale.setScalar(reading ? 1 : 1e-4);
      if (reading) { U.shL.rotation.x = -1.9; U.shR.rotation.x = -1.9; }
      const last = a.trail[a.trail.length - 1]; if (Math.hypot(a.x - last[0], a.z - last[1]) > 0.08) { a.trail.push([a.x, a.z]); if (a.trail.length > 60) a.trail.shift(); }
    } else if (a.trade === 'drum') {                                 // the drummer keeps a little behind on the crier's own track; when the crier stops, at his side
      const L = a.lead, C = TR.crier, tr = L.trail, reading = !L.path.length && (now < L.wait || !MOVE);
      let tx = a.x, tz = a.z;
      if (reading) { const fx = Math.sin(L.g.rotation.y), fz = Math.cos(L.g.rotation.y), sx = L.x + fz * (C.beside || 0.75), sz = L.z - fx * (C.beside || 0.75); if (clearWalk(Math.floor(sx), Math.floor(sz)) && !crowned(Math.floor(sx), Math.floor(sz), 0)) { tx = sx; tz = sz; } }
      else { let left = C.behind || 0.9, px = L.x, pz = L.z; for (let k = tr.length - 1; k >= 0 && left > 0; k--) { const d = Math.hypot(tr[k][0] - px, tr[k][1] - pz); if (d >= left) { tx = px + (tr[k][0] - px) * left / d; tz = pz + (tr[k][1] - pz) * left / d; left = 0; } else { left -= d; px = tr[k][0]; pz = tr[k][1]; tx = px; tz = pz; } } }
      const dx = tx - a.x, dz = tz - a.z, d = Math.hypot(dx, dz), s = Math.min(d, (L.speed || 1.3) * 1.4 * dt);
      if (MOVE && d > 0.02) { a.x += dx / d * s; a.z += dz / d * s; a.g.rotation.y = Math.atan2(dx, dz); }
      else if (reading) a.g.rotation.y = L.g.rotation.y;
      a.moving += ((MOVE && d > 0.05 ? 1 : 0) - a.moving) * Math.min(1, dt * 8);
      const sw = Math.sin(t * 6 + a.salt) * 0.6 * a.moving, beat = Math.sin(t * (reading ? 14 : 7)) * (reading ? 0.35 : 0.2);
      U.hipL.rotation.x = sw; U.hipR.rotation.x = -sw; U.shL.rotation.x = -0.75 + beat; U.shR.rotation.x = -0.75 - beat;
      a.g.position.set(a.x, Math.abs(sw) * 0.03, a.z);
    } else if (a.trade === 'fish') {                                 // a fish held up by the tail now and then, hanging from the hand
      if (now >= a.next) { a.callTo = now + (Cl.hold || 1.6) * 1400; a.next = a.callTo + 4000 + trand() * 6000; }
      U.shR.rotation.x = now < a.callTo ? -2.5 : -0.35; if (U.fish) U.fish.rotation.x = -U.shR.rotation.x;
    } else if (a.trade === 'fisher') {                               // the net held out, hanging and swaying a little
      U.shL.rotation.x = -0.5; if (U.net) { U.net.rotation.x = 0.5 + Math.sin(t * 1.3 + a.salt) * 0.06; U.net.rotation.z = Math.sin(t * 0.9 + a.salt) * 0.05; }
    } else if (a.trade === 'bread') {                                // to another spot near the market or the plaza, a halt there
      if (MOVE && !a.path.length && !a.plan.length) { const B2 = TR.bread, c = a.round[(trand() * a.round.length) | 0], R2 = B2.about || 8, dw = B2.dwell || [6, 12]; let q = null; for (let k = 0; k < 40 && !q; k++) { const c2 = c[0] + ((trand() * (2 * R2 + 1)) | 0) - R2, r2 = c[1] + ((trand() * (2 * R2 + 1)) | 0) - R2; if (a.street(c2, r2)) q = [c2, r2]; } if (q) a.plan.push({ to: q, dwell: (dw[0] + trand() * (dw[1] - dw[0])) * 1000 }); else a.wait = now + 3000; }
    }
  }
}
if (Q.get('probe') === '1') window.__trades = () => trades.map(a => ({ name: a.name, kind: a.kind, trade: a.trade, x: +a.x.toFixed(2), z: +a.z.toFixed(2), in: !!a.home3, clear: clearWalk(Math.floor(a.x), Math.floor(a.z)), over: +standsAt(a.x, a.z).toFixed(2) }));   // for QA: where every trade is, and what stands over it

function applyState(s, first) {
  state = s;
  if (s.map_rev && s.map_rev !== mapRev) { mapWant = s.map_rev; reloadMap(); }
  const now = performance.now();
  for (const ag of s.agents || []) {
    let a = actors.get(ag.name);
    const home = vis(ag.home, hash(ag.name)), target = vis(ag.target, hash(ag.name + s.turn));
    if (!a) a = makeActor(ag.name, ag.kind, home, true);
    a.home = home; a.errand = ag.errand; a.doing = SEAT ? String(ag.doing || '').replace(/\bPoE\b/g, 'pesos') : ag.doing; a.plan = [];
    if (!!ag.bankrupt !== !!a.bankrupt) { a.bankrupt = !!ag.bankrupt; peopleDirty = true; }   // coloured again
    if (first) continue;
    if (ag.errand !== 'work' && ag.errand !== 'home') {
      a.plan.push({ to: target, dwell: SPEED * 180 + rand() * 1500, coin: ag.errand === 'market' ? ag.flow : 0 });
      a.plan.push({ to: home, dwell: 0 });
      a.wait = now + rand() * SPEED * 120;
    } else a.plan.push({ to: home, dwell: 0 });
  }
  if (s.crowd) crowdPull = s.crowd;
  if (bay && s.crowd && s.crowd.fleets_home && s.turn !== lastShipTurn) { lastShipTurn = s.turn; shipComes(s.crowd.fleets_home, now); }   // a fleet home this turn: a ship sails in (A5, the isometric page's rule)
  if (Q.get('pull')) { const [mk, wf, ct] = Q.get('pull').split(',').map(Number); crowdPull = { market: isFinite(mk) ? mk : crowdPull.market, wharf: isFinite(wf) ? wf : crowdPull.wharf, content: isFinite(ct) ? ct : crowdPull.content }; }   // ?pull=market,wharf,content: the three figures forced, to look at one
  if (!actors.has('El Gobernador') && s.palace) makeActor('El Gobernador', 'gobernador', vis(s.palace, 1), true);
  const forced = Q.get('season'), W = s.weather || {};                // two lights, dry and rainy (Daniel, 2026-12-16: this is the Caribbean, not four seasons): rainy from the calendar's season light.rainy_from on. ?season=dry|rainy to look at one
  seasonForced = forced === 'dry' || forced === 'rainy' ? forced : '';
  seasonRainy = (W.season || 1) >= (VOX.light.rainy_from || 3); squalls = W.rain || [];
  pickLight(first);
  if (!reloading) spreadFx(s);                                     // a turn that changes the map: the redraw's own run places them, on the new town (studio QA recheck of C2: the turn's run read the old town, and the work was done twice)
  online = true; renderHud(); renderTurn(s);
  takeThoughts(s.thoughts);
}
/* The follow camera (plan step 2.5; key c, or ?follow=1): the eye goes down to the street and keeps with one head of
   house: whoever spoke last, once the one it is with has had the time in camera.dwell_s; with nobody speaking, a head
   of house who is out on an errand. It moves the eye and what it looks at by the same step, so turning and zooming by
   hand still work while it follows. */
let glide = null;
let follow = false, followed = null, followedSpoke = false, followSince = 0, speaker = null, speakerAt = 0;
function setFollow(on) {
  follow = on; followed = null; glide = null; swing = null; hiddenFor = 0; raised = false; clearFor = 0;
  controls.enablePan = !on;                                          // right-drag moved the view and it sprang back to the person (step 2.5 QA): while following it does nothing
  document.body.classList.toggle('following', on);
  if (!on) renderHud();
}
function pickFollowed(now) {
  const C = VOX.camera || {}, dwell = (C.dwell_s || 8) * 1000;
  const fresh = speaker && speaker !== followed && now - speakerAt < 30000 && (!speaker.notable || now < speaker.bubbleUntil);   // a notable whose line is down (its hour past, or night) does not call the eye
  let next = null, spoke = false;
  if (seatHouse) {                                                   // the seat: the eye keeps to its own head of house, whoever speaks
    next = [...actors.values()].find(a => a.name === seatHouse && !a.notable) || null;
    if (!next || next === followed) return;
  }
  else if (followed && now - followSince < dwell && !(fresh && !followedSpoke)) return;   // a line just said takes the eye at once from one who said nothing; one who spoke keeps the stay
  else if (fresh) { next = speaker; spoke = true; }
  else if (!followed || (!followed.path.length && now - followSince > 3 * dwell)) {   // nobody new has spoken: a head of house who is out walking, else any head of house; never one of the nameless crowd
    const heads = [...actors.values()].filter(a => a.house && !a.leader), out = heads.filter(a => a.path.length);
    next = out.length ? out[Math.floor(now / dwell) % out.length] : (followed || heads[0] || null);
  }
  if (next && next !== followed) {
    followedSpoke = spoke;
    if (spoke && SHOT !== 'follow') next.bubbleUntil = lineUntil(next, now, now + (C.bubble_s || 9) * 1000);   // the line stays up for its whole time from when the eye arrives; a notable's not past its hour, nor brought back at night (studio QA, 2026-12-17: a one-frame flash after dusk)
    const first = !followed;
    followed = next; followSince = now;
    if (first) {                                                    // the first one is a cut: the eye comes down to the street
      controls.target.set(next.x, 0.6, next.z);
      camera.position.copy(controls.target).addScaledVector(new THREE.Vector3(1, C.height || 0.7, 1).normalize(), C.distance || 11);
      glide = null; swing = null;
    } else {                                                        // after that the eye glides to the next one, however far (Daniel, 2026-12-16), rising over the roofs on the way
      const dist = Math.hypot(next.x - controls.target.x, next.z - controls.target.z);
      swing = null; hiddenFor = 0;                                  // a glide and a swing at once lost the eye its distance: the swing threw away the glide's lift, the glide took it off again (studio QA recheck of B5, 2026-12-19: 11 tiles down to 3)
      glide = { x: controls.target.x, z: controls.target.z, t0: now, lift: 0,
                dur: Math.max(C.glide_min_s || 1.2, Math.min(C.glide_max_s || 6, dist / (C.glide_speed || 30))) * 1000,
                arc: Math.min(C.glide_lift_max || 60, dist * (C.glide_lift || 0.3)) };
      followSince = now + glide.dur;                               // the stay, and the line's time, count from when the eye arrives
      if (spoke && SHOT !== 'follow') next.bubbleUntil = lineUntil(next, now, followSince + (C.bubble_s || 9) * 1000);
    }
    renderHud();
  }
}
function updateFollow(dt, now) {
  pickFollowed(now);
  if (!followed) return;
  let dx, dz;
  if (glide) {                                                      // a glide starts slowly and ends slowly, in a time set by its length
    const u = Math.min(1, (now - glide.t0) / glide.dur), e = u * u * (3 - 2 * u), lift = glide.arc * Math.sin(Math.PI * u);
    dx = glide.x + (followed.x - glide.x) * e - controls.target.x; dz = glide.z + (followed.z - glide.z) * e - controls.target.z;
    camera.position.y += lift - glide.lift; glide.lift = lift;
    if (u >= 1) glide = null;
  } else {
    const k = 1 - Math.exp(-dt * ((VOX.camera || {}).ease || 3));
    dx = (followed.x - controls.target.x) * k; dz = (followed.z - controls.target.z) * k;
  }
  controls.target.x += dx; controls.target.z += dz; camera.position.x += dx; camera.position.z += dz;
  keepInSight(dt, now);
}
/* Line of sight (docs/view/VISTA_PLAN.md, B5; step 2.5 QA, finding 2: on the 1600 layer the followed speaker was behind a
   roof or a tree in 11% of the samples, the bubble pointing at the roof). The line from the eye to the followed
   head, and to the chest, is tested against the city's own boxes (trees and ships at rest included), kept in a grid
   of tiles. When both are cut for camera.sight.wait_s, the eye swings round the person, at the same distance, by
   the smallest turn or rise that clears the line (sight.turns, degrees either way; sight.rises, degrees up), over
   sight.swing_s. Not while a glide is on, nor while the hand turns the view; after a swing, or a search that found
   nothing, it waits sight.rest_s before it looks again. */
let sightBox = null, sightCell = null, sightList = null, sightStamp = null, sightGen = 0;
function buildSight() { const it = sightMaker(); while (!it.next().done); }
function* sightMaker() {                                             // yields wherever its work has taken scale.redraw_ms (plan C3: 23 to 33 ms in one frame at every 1586 turn); the old grid serves until the new one is whole
  const slice = VOX.scale.redraw_ms || 10; let tY = performance.now(); const due = () => performance.now() - tY > slice;
  const src = boxes.concat(dynBoxes).filter(b => b[4] > 0.05 && b[4] - b[1] > 0.01);   // all that stands above the street: a floor slab hides no one (a cut at the knee left low walls out, which cut the line to the chest)
  const n = src.length, F = new Float32Array(n * 6), cnt = new Int32Array(COLS * ROWS + 1);
  const span = (b, f) => { const c0 = Math.max(0, Math.floor(b[0])), c1 = Math.min(COLS - 1, Math.floor(b[3] - 1e-4)), r0 = Math.max(0, Math.floor(b[2])), r1 = Math.min(ROWS - 1, Math.floor(b[5] - 1e-4)); for (let r = r0; r <= r1; r++) for (let c = c0; c <= c1; c++) f(r * COLS + c); };
  for (let i = 0; i < n; i++) { if ((i & 1023) === 1023 && due()) { yield; tY = performance.now(); } const b = src[i]; for (let k = 0; k < 6; k++) F[i * 6 + k] = b[k]; span(b, j => cnt[j + 1]++); }
  for (let j = 0; j < COLS * ROWS; j++) cnt[j + 1] += cnt[j];
  if (due()) { yield; tY = performance.now(); }
  const list = new Int32Array(cnt[COLS * ROWS]), fill = cnt.slice(0, COLS * ROWS);
  for (let i = 0; i < n; i++) { if ((i & 1023) === 1023 && due()) { yield; tY = performance.now(); } span(src[i], j => { list[fill[j]++] = i; }); }
  sightBox = F; sightCell = cnt; sightList = list; sightStamp = new Uint32Array(n); sightGen = 0;
}
function sightCut(ax, ay, az, bx, by, bz) {                          // is the segment from a to b cut by a box? b's own box (one stood inside) does not count
  if (!sightBox) return false;
  const dx = bx - ax, dy = by - ay, dz = bz - az, gen = ++sightGen, F = sightBox;
  const test = (c, r) => {                                           // the boxes of one tile
    if (c < 0 || r < 0 || c >= COLS || r >= ROWS) return false;
    for (let k = sightCell[r * COLS + c], e = sightCell[r * COLS + c + 1]; k < e; k++) {
      const i = sightList[k]; if (sightStamp[i] === gen) continue; sightStamp[i] = gen;
      const o = i * 6;
      if (bx >= F[o] && bx <= F[o + 3] && by >= F[o + 1] && by <= F[o + 4] && bz >= F[o + 2] && bz <= F[o + 5]) continue;
      let t0 = 0, t1 = 1, ok = true;
      for (const [a, d, lo, hi] of [[ax, dx, F[o], F[o + 3]], [ay, dy, F[o + 1], F[o + 4]], [az, dz, F[o + 2], F[o + 5]]]) {
        if (Math.abs(d) < 1e-9) { if (a < lo || a > hi) { ok = false; break; } continue; }
        let u = (lo - a) / d, v = (hi - a) / d; if (u > v) [u, v] = [v, u];
        t0 = Math.max(t0, u); t1 = Math.min(t1, v); if (t0 > t1) { ok = false; break; }
      }
      if (ok) return true;
    }
    return false;
  };
  let c = Math.floor(ax), r = Math.floor(az);                        // every tile the line crosses, none skipped (a walk in steps missed corners: one hidden moment in seven, against three's ray test)
  const c1 = Math.floor(bx), r1 = Math.floor(bz), sc = Math.sign(dx), sr = Math.sign(dz);
  const tdc = sc ? Math.abs(1 / dx) : Infinity, tdr = sr ? Math.abs(1 / dz) : Infinity;
  let tc = sc > 0 ? (c + 1 - ax) * tdc : sc < 0 ? (ax - c) * tdc : Infinity, tr = sr > 0 ? (r + 1 - az) * tdr : sr < 0 ? (az - r) * tdr : Infinity;
  for (let n = 0; n < 4 * (COLS + ROWS); n++) {
    if (test(c, r)) return true;
    if (c === c1 && r === r1) break;
    if (tc < tr) { if (tc > 1) break; c += sc; tc += tdc; } else { if (tr > 1) break; r += sr; tr += tdr; }
  }
  return false;
}
function eyeRoom(e, r) {                                             // is the eye at least r tiles from every box? (a roof at arm's length fills the picture though the line is clear)
  if (!sightBox) return true;
  const c0 = Math.max(0, Math.floor(e.x - r)), c1 = Math.min(COLS - 1, Math.floor(e.x + r)), r0 = Math.max(0, Math.floor(e.z - r)), r1 = Math.min(ROWS - 1, Math.floor(e.z + r)), F = sightBox;
  for (let rr = r0; rr <= r1; rr++) for (let c = c0; c <= c1; c++) for (let k = sightCell[rr * COLS + c], end = sightCell[rr * COLS + c + 1]; k < end; k++) {
    const o = sightList[k] * 6;
    const dx = Math.max(F[o] - e.x, 0, e.x - F[o + 3]), dy = Math.max(F[o + 1] - e.y, 0, e.y - F[o + 4]), dz = Math.max(F[o + 2] - e.z, 0, e.z - F[o + 5]);
    if (dx * dx + dy * dy + dz * dz < r * r) return false;
  }
  return true;
}
function inSight(e, a) {                                             // the head, or failing it the chest, seen from e
  const top = a.g.userData.top;
  return !sightCut(e.x, e.y, e.z, a.x, top * 0.92, a.z) || !sightCut(e.x, e.y, e.z, a.x, top * 0.6, a.z);
}
let swing = null, hiddenFor = 0, sightRest = 0, handOn = false, raised = false, clearFor = 0;
controls.addEventListener('start', () => { handOn = true; swing = null; raised = false; });   // the hand's own angle is kept
controls.addEventListener('end', () => { handOn = false; });
const sightLog = window.__sight = { checks: 0, hidden: 0, swings: 0, fails: 0, settles: 0 };   // for tools and QA; changes nothing
const vOff = new THREE.Vector3(), vEye = new THREE.Vector3();
const SIGHT_OFF = Q.get('sight') === '0';                           // ?sight=0: the camera as it was, to compare
if (Q.get('probe') === '1') window.__boxesIn = (x0, z0, x1, z1) => boxes.filter(b => b[0] < x1 && b[3] > x0 && b[2] < z1 && b[5] > z0).map(b => b.slice(0, 6).map(v => +v.toFixed(3)));   // for QA: the city's boxes over one patch of ground
if (Q.get('probe') === '1') window.__mesh = () => ({ ground: groundMesh, city: cityMesh, mover: moverMesh, people: peopleMesh, scene, renderer, camera, sun });   // for QA: the meshes, to time what each costs
if (Q.get('probe') === '1') window.__follow = () => { const v = camera.position.clone().sub(controls.target); return { elev: +(90 - Math.acos(v.y / v.length()) * 180 / Math.PI).toFixed(1), dist: +v.length().toFixed(1), who: followed && followed.name, swing: !!swing, glide: !!glide, raised, sight: Object.assign({}, sightLog) }; };   // for QA: how high the follow camera looks from, in degrees over the street
if (Q.get('probe') === '1') window.__people = { actors, look, controls, make: makeActor };   // for QA: the people, the eye put on any spot, and a figure of any kind made, for a picture of one figure or a line-up
if (Q.get('probe') === '1') window.__redraw = async () => { const t = performance.now(); await loadMap(); return Object.assign({ all: Math.round(performance.now() - t) }, window.__rebuild); };   // for QA: one redraw of the map, timed
if (Q.get('probe') === '1') window.__light = () => ({ day: +DAYP.toFixed(3), turn: state && state.turn, season: seasonNow, rain: +RAIN.toFixed(3), wet: +WET.toFixed(3), sunset: +SUNSET.toFixed(3), step: sunStep, night: +NIGHT.toFixed(3), sky: '#' + scene.background.getHexString(), sun: '#' + sun.color.getHexString(), power: +sun.intensity.toFixed(3) });   // for QA: the light this moment
if (Q.get('probe') === '1') window.__seen = () => {                  // for QA: is the followed one hidden, by three's own ray test on the drawn meshes (not the grid above)
  if (!follow || !followed || !cityMesh) return null;
  const rc = new THREE.Raycaster(), o = camera.position, cut = [];
  for (const f of [0.92, 0.6]) {
    const d = new THREE.Vector3(followed.x, followed.g.userData.top * f, followed.z).sub(o), L = d.length();
    rc.set(o, d.normalize()); rc.far = Math.max(0, L - 0.05);
    cut.push(rc.intersectObjects(moverMesh ? [cityMesh, moverMesh] : [cityMesh], false).length > 0);
  }
  return { hidden: cut[0] && cut[1], mine: !inSight(camera.position, followed), crowded: !eyeRoom(camera.position, (((VOX.camera || {}).sight || {}).room) || 1.5), glide: !!glide, swing: !!swing, hand: handOn, name: followed.name };   // crowded: the page's own test, not three's
};
function keepInSight(dt, now) {
  const S = (VOX.camera || {}).sight || {}, T = controls.target;
  if (SIGHT_OFF) return;
  if (swing) {                                                       // under way: round the person, at the same distance
    const u = Math.min(1, (now - swing.t0) / swing.dur), e = u * u * (3 - 2 * u), th = swing.th0 + swing.dth * e, ph = swing.ph0 + swing.dph * e;
    camera.position.set(T.x + swing.r * Math.sin(ph) * Math.sin(th), T.y + swing.r * Math.cos(ph), T.z + swing.r * Math.sin(ph) * Math.cos(th));
    if (u >= 1) { swing = null; sightRest = now + (S.rest_s == null ? 1.5 : S.rest_s) * 1000; }
    return;
  }
  if (glide || handOn || SHOT || now < sightRest) { hiddenFor = 0; return; }
  sightLog.checks++;
  const room = S.room == null ? 1.5 : S.room;
  if (inSight(camera.position, followed) && eyeRoom(camera.position, room)) { hiddenFor = 0; settle(dt, now, S, T, room); return; }
  sightLog.hidden++; clearFor = 0;
  if ((hiddenFor += dt) < (S.wait_s == null ? 0.3 : S.wait_s)) return;
  hiddenFor = 0;
  vOff.subVectors(camera.position, T);
  const r = vOff.length(), th0 = Math.atan2(vOff.x, vOff.z), ph0 = Math.acos(Math.max(-1, Math.min(1, vOff.y / r))), rad = Math.PI / 180;
  const turns = [0, ...(S.turns || [25, 50, 75, 100, 130, 160, 180])], rises = S.rises || [0, 10, 20, 30, 45];
  const tries = [];
  for (const t of turns) for (const s of t ? [1, -1] : [1]) for (const up of rises) if (t || up) tries.push([s * t * rad, -up * rad, t + 1.5 * up]);   // a turn costs its degrees, a rise half again: the street view is kept if it can be
  tries.sort((p, q) => p[2] - q[2]);
  for (const [dth, dph] of tries) {
    const ph = Math.max(0.2, Math.min(controls.maxPolarAngle, ph0 + dph)), th = th0 + dth;
    vEye.set(T.x + r * Math.sin(ph) * Math.sin(th), T.y + r * Math.cos(ph), T.z + r * Math.sin(ph) * Math.cos(th));
    if (!inSight(vEye, followed) || !eyeRoom(vEye, room)) continue;   // the person seen, and room round the eye (an eye inside a wall sees nobody: both lines start in it)
    swing = { t0: now, dur: (S.swing_s == null ? 0.9 : S.swing_s) * 1000, r, th0, ph0, dth, dph: ph - ph0 };
    sightLog.swings++; if (ph < ph0 - 1e-3) raised = true;   // a rise is given back once the street view is clear again (settle)
    return;
  }
  sightLog.fails++; sightRest = now + (S.rest_s == null ? 1.5 : S.rest_s) * 1000;   // nowhere clear (under a porch, say): leave it and look again later
}
/* The eye comes back down (studio QA of B5, 2026-12-18, finding 1: every rise was kept, and in four minutes the eye
   climbed from 26 to about 56 degrees over the street). After a swing that rose, once the person has been in clear
   sight for camera.sight.settle_s, the eye swings back down round the person to the street view's angle
   (camera.height), or halfway if only that is clear, over sight.settle_swing_s. The hand's own angle is kept. */
function settle(dt, now, S, T, room) {
  if (!raised) return;
  const ch = (VOX.camera || {}).height == null ? 0.7 : VOX.camera.height, home = Math.acos(ch / Math.hypot(1, ch, 1));
  vOff.subVectors(camera.position, T);
  const r = vOff.length(), th0 = Math.atan2(vOff.x, vOff.z), ph0 = Math.acos(Math.max(-1, Math.min(1, vOff.y / r)));
  if (ph0 >= home - 0.03) { raised = false; clearFor = 0; return; }
  if ((clearFor += dt) < (S.settle_s == null ? 3 : S.settle_s)) return;
  clearFor = 0;
  for (const f of [1, 0.5]) {
    const ph = Math.min(controls.maxPolarAngle, ph0 + (home - ph0) * f);
    vEye.set(T.x + r * Math.sin(ph) * Math.sin(th0), T.y + r * Math.cos(ph), T.z + r * Math.sin(ph) * Math.cos(th0));
    if (!inSight(vEye, followed) || !eyeRoom(vEye, room)) continue;
    swing = { t0: now, dur: (S.settle_swing_s == null ? 2 : S.settle_swing_s) * 1000, r, th0, ph0, dth: 0, dph: ph - ph0 };
    sightLog.settles++;
    return;
  }
  sightRest = now + (S.rest_s == null ? 1.5 : S.rest_s) * 1000;
}
/* Day light from the turn's season (plan step 2.5): light.seasons in studio/voxels.json gives each season its sky, haze,
   sun and strengths; the light eases to them. The sun does not move, so the city's shadow is not drawn again. */
const lightGoal = { skyLight: new THREE.Color(), sky: new THREE.Color(), fog: new THREE.Color(), sun: new THREE.Color(), ambient: new THREE.Color(), sunPower: 2.2, skyPower: 1.1, fogNear: 260, fogFar: 900, on: false };
let seasonNow = '', seasonForced = '', seasonRainy = false, squalls = [];
function pickLight(at_once) {                                      // the rainy light in the rainy season, and under a squall in any season
  const key = seasonForced || (seasonRainy || RAIN > ((VOX.weather || {}).rain || {}).grey_from ? 'rainy' : 'dry');
  if (key !== seasonNow) setSeason(key, at_once);
}
/* Rain, wind and waves (the 2D stream view's effects, docs/view/FX_PLAN.md stages 1 and 4, in this view): the same wind
   (windAt) and the same squalls (the state's weather, [start, end, strength] as shares of the turn's day) as
   /spectate, so the two views rain at the same moment. A squall brings the rainy light, slanted streaks round what
   the eye looks at, and people who hurry; on the sea, glints come and go and drift with the wind. Numbers are in
   studio/voxels.json under 'weather'. ?rain=0..1 holds a strength, to look at it; a fixed shot has no rain unless asked. */
const RAIN_FORCED = Q.get('rain');
let RAIN = 0, WIND = 0.5, rainMesh = null, rainSeed = null, glintMesh = null, glints = [];
const m4 = new THREE.Matrix4(), q0 = new THREE.Quaternion(), vP = new THREE.Vector3(), vS = new THREE.Vector3();
function windAt(t) {
  const base = 0.5 + 0.2 * Math.sin(t / 41000) + 0.12 * Math.sin(t / 13300 + 1.7);
  const gust = Math.pow(Math.max(0, Math.sin(t / 5300 + 0.4 * Math.sin(t / 17000))), 6) * 0.3;
  return Math.max(0, Math.min(1, base + gust));
}
function rainAt(p) {                                                // how hard it rains now, 0..1: each squall builds and dies over a few hundredths of the day
  let r = 0;
  for (const [a, b, k] of squalls) { const ramp = Math.min(1, (p - a + 0.03) / 0.03, (b + 0.03 - p) / 0.03); if (ramp > 0) r = Math.max(r, k * ramp); }
  return r;
}
function initWeather() {
  const Wd = VOX.weather || {}, R = Wd.rain || {}, V = Wd.waves || {};
  const n = R.streaks || 1800, g = new THREE.BufferGeometry();
  rainSeed = new Float32Array(n * 3); for (let i = 0; i < n * 3; i++) rainSeed[i] = Math.random();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(n * 6), 3).setUsage(THREE.DynamicDrawUsage));
  rainMesh = new THREE.LineSegments(g, new THREE.LineBasicMaterial({ color: R.color || '#dfe8f2', transparent: true, opacity: 0, depthWrite: false, fog: false }));
  rainMesh.frustumCulled = false; rainMesh.visible = false; scene.add(rainMesh);
  const want = V.glints || 900; glints = [];
  let seed = 11; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647;   // the same places on every load, so two pictures of the water compare
  for (let k = 0; k < want; k++) glints.push({ x: rnd(), z: rnd(), ph: rnd(), len: 0.5 + rnd() * 0.9, sp: 0.7 + rnd() * 0.6 });
  glintMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.02, 1), new THREE.MeshBasicMaterial({ color: V.color || '#cfe6f2', transparent: true, opacity: V.opacity == null ? 0.55 : V.opacity, depthWrite: false }), Math.max(1, glints.length));
  glintMesh.frustumCulled = false; scene.add(glintMesh);
}
function updateWeather(dt, now) {
  if (!rainMesh) initWeather();
  const Wd = VOX.weather || {}, R = Wd.rain || {}, V = Wd.waves || {};
  WIND = SHOT ? 0.5 : windAt(now);                                  // a fixed shot has a fixed wind
  const p = DAYP = DAY_FORCED != null ? Math.max(0, Math.min(1, +DAY_FORCED || 0)) : (SHOT ? 0.4 : SEAT ? (now - seatDay < SPEED * 1000 ? (0.4 + (now - seatDay) / (SPEED * 1000)) % 1 : 0.4) : paused ? DAYP : Math.min(1, (now - turnStart) / (SPEED * 1000)));   // a pause keeps the hour it was (it flashed to midday: studio QA)
  const rainGoal = RAIN_FORCED != null ? Math.max(0, Math.min(1, +RAIN_FORCED || 0)) : (SHOT || !FX ? 0 : rainAt(p));   // fx=0: no rain unless forced
  RAIN = RAIN_FORCED != null || SHOT ? rainGoal : RAIN + (rainGoal - RAIN) * Math.min(1, dt / (R.build_s || 2.5));   // a squall builds and dies over a few seconds, so the streets empty one by one (it came in a third of a second: studio QA, 2026-12-16)
  pickLight(false);
  rainMesh.visible = RAIN > 0.01;
  if (rainMesh.visible) {                                           // streaks in a box round what the eye looks at, sized by how far the eye stands
    const n = rainSeed.length / 3, show = Math.max(1, Math.floor(n * RAIN)), a = rainMesh.geometry.attributes.position, P = a.array;
    const dist = camera.position.distanceTo(controls.target), S = Math.max(14, Math.min(R.box_max || 700, dist * 1.5)), Hh = Math.min(S * 0.75, R.height_max || 40), len = Math.max(Hh, S * 0.5) * (R.length || 0.04);   // wide enough to cover the picture from high up, never a tall leaning column (studio QA, 2026-12-16)
    const slant = (R.slant || 0.15) + (R.slant_wind || 0.45) * WIND, fall = now / 1000 * (R.fall || 1.7), cx = controls.target.x, cz = controls.target.z;
    for (let i = 0; i < show; i++) {
      const f = 1 - ((rainSeed[i * 3 + 1] + fall * (0.8 + 0.4 * rainSeed[i * 3 + 2])) % 1), y = f * Hh;
      const x = cx + (rainSeed[i * 3] - 0.5) * S - slant * (y - Hh / 2), z = cz + (rainSeed[i * 3 + 2] - 0.5) * S, o = i * 6;
      P[o] = x; P[o + 1] = y; P[o + 2] = z; P[o + 3] = x - slant * len; P[o + 4] = y + len; P[o + 5] = z;
    }
    a.needsUpdate = true; rainMesh.geometry.setDrawRange(0, show * 2);
    rainMesh.material.opacity = (R.opacity || 0.5) * (0.5 + 0.5 * RAIN) * (1 - 0.5 * NIGHT);
  }
  const per = (V.period_s || 2.6) * 1000, drift = (V.drift || 0.5) * (0.3 + WIND), y = (VOX.ground['0'] || [0, -1])[1] * B + 0.012, wide = V.width || 0.12;
  const gd = camera.position.distanceTo(controls.target), GS = Math.max(V.box_min || 40, Math.min(V.box_max || 260, gd * 1.8)), gx = controls.target.x, gz = controls.target.z, big = Math.max(1, GS / 90);
  for (let i = 0; i < glints.length; i++) {                         // a glint grows, drifts downwind and dies, then comes again; they lie on the water round what the eye looks at, each at a place of its own that does not move with the eye
    const G = glints[i], u = (((SHOT ? 0 : now) / per) * G.sp + G.ph) % 1;   // a fixed shot holds them, so two pictures of the water compare
    const x = gx + ((G.x * GS - gx) % GS + GS) % GS - GS / 2, z = gz + ((G.z * GS - gz) % GS + GS) % GS - GS / 2;
    const wet = x < 0 || z < 0 || x >= COLS || z >= ROWS || tileAt(Math.floor(x), Math.floor(z)) === T.WATER, k = wet ? Math.sin(Math.PI * u) : 0;
    vP.set(x + drift * u, y, z); vS.set(Math.max(0.001, G.len * k * big), 1, Math.max(0.001, wide * k * big));
    glintMesh.setMatrixAt(i, m4.compose(vP, q0, vS));
  }
  glintMesh.instanceMatrix.needsUpdate = true;
  glintMesh.material.opacity = (V.opacity == null ? 0.55 : V.opacity) * (1 - 0.6 * NIGHT);
}
function setSeason(n, at_once) {
  const L = VOX.light, S = ((L.seasons || {})[String(n)]) || {};
  seasonNow = n;
  lightGoal.sky.set(S.sky || L.sky); lightGoal.skyLight.set(S.sky_light || S.sky || L.sky); lightGoal.fog.set(S.fog || L.fog); lightGoal.sun.set(S.sun || L.sun); lightGoal.ambient.set(S.ambient || L.ambient);
  lightGoal.sunPower = S.sun_power == null ? 2.2 : S.sun_power; lightGoal.skyPower = S.sky_power == null ? 1.1 : S.sky_power;
  lightGoal.fogNear = S.fog_near == null ? 260 : S.fog_near; lightGoal.fogFar = S.fog_far == null ? 900 : S.fog_far;   // where the haze starts and where it hides everything, in tiles from the eye: nearer under a rainy sky
  lightGoal.on = true;
  if (at_once) easeLight(1);
}
const dayNow = { skyLight: new THREE.Color(), sky: new THREE.Color(), fog: new THREE.Color(), sun: new THREE.Color(), ambient: new THREE.Color(), sunPower: 2.2, skyPower: 1.1, fogNear: 260, fogFar: 900, on: false };
const nightCol = { sky: new THREE.Color(), fog: new THREE.Color(), sun: new THREE.Color(), ambient: new THREE.Color() };
function easeLight(k) {                                             // the day's light eases to the season's; the night is laid over it by how dark it is (NIGHT, 0..1)
  if (!lightGoal.on) return;
  if (!dayNow.on) { k = 1; dayNow.on = true; }
  dayNow.sky.lerp(lightGoal.sky, k); dayNow.skyLight.lerp(lightGoal.skyLight, k); dayNow.fog.lerp(lightGoal.fog, k); dayNow.sun.lerp(lightGoal.sun, k); dayNow.ambient.lerp(lightGoal.ambient, k);
  dayNow.sunPower += (lightGoal.sunPower - dayNow.sunPower) * k; dayNow.skyPower += (lightGoal.skyPower - dayNow.skyPower) * k;
  dayNow.fogNear += (lightGoal.fogNear - dayNow.fogNear) * k; dayNow.fogFar += (lightGoal.fogFar - dayNow.fogFar) * k;
  if (scene.fog) { scene.fog.near = dayNow.fogNear; scene.fog.far = dayNow.fogFar; }
  const N = (VOX.weather || {}).night || {}, n = NIGHT;
  nightCol.sky.set(N.sky || '#0b1030'); nightCol.fog.set(N.fog || '#0d1330'); nightCol.sun.set(N.moon || '#8fa4d8'); nightCol.ambient.set(N.ambient || '#1a2038');
  scene.background.copy(dayNow.sky).lerp(nightCol.sky, n); if (scene.fog) scene.fog.color.copy(dayNow.fog).lerp(nightCol.fog, n);
  const SS = (VOX.light || {}).sunset || {}, warm = SUNSET * (seasonNow === 'rainy' ? (SS.rainy == null ? 0.4 : SS.rainy) : 1);   // the evening's warm low sun, less of it under an overcast sky
  sunsetCol.set(SS.sun || '#ffb36b');
  sun.color.copy(dayNow.sun).lerp(sunsetCol, warm).lerp(nightCol.sun, n); hemi.color.copy(dayNow.skyLight).lerp(nightCol.sun, n);   // 'sky_light': what the sky throws down, which is the colour of every shadow on the ground; the sky's own blue made them green-grey (studio QA, 2026-12-16)
  hemi.groundColor.copy(dayNow.ambient).lerp(nightCol.ambient, n);
  const dayPower = dayNow.sunPower * (1 - (1 - (SS.power_share == null ? 0.8 : SS.power_share)) * warm);   // a share of the day's sun: a fixed figure brightened the overcast evening (0.80 to 1.12)
  sun.intensity = dayPower + ((N.moon_power == null ? 0.45 : N.moon_power) - dayPower) * n;
  hemi.intensity = dayNow.skyPower + ((N.sky_power == null ? 0.5 : N.sky_power) - dayNow.skyPower) * n;
  sun.shadow.intensity = 1 - (1 - (N.shadow == null ? 0.25 : N.shadow)) * n;   // the moon throws only a faint shadow (Daniel, 2026-12-21: "shadows at midnight")
}
/* Night (the 2D view's, docs/view/FX_PLAN.md stage 4): over the last part of the turn's day the light goes to a blue
   moonlight, and lights come on: a window in the houses where someone is home, and the lanterns, which flicker.
   They go out at dawn, in the first part of the next day. ?day=0..1 holds a moment of the day, to look at it. */
let stallsAt = null, stallsRev = null;
function stallsMid() {
  if (stallsRev !== MAP.rev) { const S = (MAP.placements || []).filter(p => /^puesto/.test(p.sprite)); stallsRev = MAP.rev; stallsAt = S.length ? [S.reduce((a, p) => a + p.c + p.w / 2, 0) / S.length, S.reduce((a, p) => a + p.r + p.d / 2, 0) / S.length] : null; }
  return stallsAt;
}
function sideOf(x, z) {                                             // on which side of the picture a spot lies, -1 left .. 1 right; behind the eye, the other way round
  v3.set(x, 0, z).project(camera);
  return Math.max(-1, Math.min(1, v3.z > 1 ? -v3.x : v3.x));
}
let placeSpots = {};
const MOVING_PLACES = { cart: 'carreta', works: 'obra', crier: 'pregonero', dogs: 'perro', cathedral: 'catedral' };   // the sounds' moving places (VISTA_PLAN E), as the sound map names them
function placeAt(k) {                                                // where a sound's place is, in the world: the dock, the stalls' middle, the ship that salutes, and the moving places
  if (k in MOVING_PLACES) return placeSpots[k] || null;
  if (k === 'ship' && saluteShip) return [saluteShip.x + 0.5, saluteShip.y + 0.5];
  if (k === 'market') { const st = stallsMid(); if (st) return st; }
  const q = (MAP.landmarks || {})[k === 'market' ? 'market' : 'dock'];
  return q ? [q[0] * VS, q[1] * VS] : null;
}
function saluteOnly() {                                             // fx=0 with boats=1: the salute keeps its place; the short sounds are heard as before places
  const p = placeNear(), o = { salute: p.salute, salutePan: p.salutePan };
  window.__sound.near = o; return o;
}
function placeNear() {                                              // for the sound (the 2D view's rule): how near what the eye looks at is to the harbour and to the market, 0..1, fainter from high up, and on which side of the picture each lies
  const dist = camera.position.distanceTo(controls.target), vw = Math.max(12, dist * 1.2), zf = Math.max(0.3, Math.min(1, 1 - (dist - 30) / 220)), out = {};
  const near = q => zf * Math.max(0, Math.min(1, 1.25 - Math.hypot(q[0] - controls.target.x, q[1] - controls.target.z) / (vw * 0.55)));
  for (const k of ['harbour', 'market']) {
    const q = placeAt(k);                                            // the market is where the stalls stand (the 2D view's rule), else the map's mark
    out[k] = q ? near(q) : 0; out[k + 'Pan'] = q ? sideOf(q[0], q[1]) : 0;
  }
  const s = saluteShip ? placeAt('ship') : null;                     // the salute comes from the ship that fires it (A6)
  out.salute = s ? near(s) : null; out.salutePan = s ? sideOf(s[0], s[1]) : null;
  const tx = controls.target.x, tz = controls.target.z, spots = {};   // the moving places: the cart, the nearest busy works, the crier, the nearest dog; the third value: busy (the cart rolling, the works by day)
  const cart = beasts.find(b => b.cart && !b.hidden); if (cart) spots.cart = [cart.x, cart.z, cart.moving > 0.3];
  const cr = trades.find(a => a.trade === 'crier' && !a.home3); if (cr) spots.crier = [cr.x, cr.z, true];
  const workDay = DAYP > 0.08 && DAYP < 0.82 && RAIN < 0.35;           // as the crews' dust and blows
  let bd = Infinity; for (const w of workSites) { const x = w.p.c + w.p.w / 2, z = w.p.r + w.p.d / 2, d = Math.hypot(x - tx, z - tz); if (d < bd) { bd = d; spots.works = [x, z, workDay]; } }
  bd = Infinity; for (const b of beasts) if (b.kind === 'dog' && !b.hidden) { const d = Math.hypot(b.x - tx, b.z - tz); if (d < bd) { bd = d; spots.dogs = [b.x, b.z, true]; } }
  const cat = (MAP.placements || []).find(p => /^catedral/.test(p.sprite)); if (cat) spots.cathedral = [cat.c + cat.w / 2, cat.r + cat.d / 2, true];   // the bell's place (it is heard from anywhere, louder near it)
  placeSpots = spots; out.places = {};
  for (const k in spots) out.places[k] = [near(spots[k]), sideOf(spots[k][0], spots[k][1]), spots[k][2]];
  return out;
}
const DAY_FORCED = Q.get('day');
let moverMesh = null, splashMesh = null, splashes = [];
function updateMovers(now, still) {                                 // ships ride the swell; trees lean with the wind, the crown more than the trunk (the 2D view's, FX plan stage 1)
  if (!moverMesh || !moverSrc) return;
  const dynBoxes = moverSrc.dyn, movers = moverSrc.mov;              // the lists the mesh was made from: they sway on while the city's next boxes are being made
  const Mv = (VOX.weather || {}).movers || {}, bob = still ? 0 : (Mv.bob == null ? 0.05 : Mv.bob), lean = still ? 0 : (Mv.lean == null ? 0.05 : Mv.lean) + (Mv.lean_wind == null ? 0.16 : Mv.lean_wind) * WIND, swing = still ? 0 : (Mv.sway == null ? 0.025 : Mv.sway) + (Mv.sway_wind == null ? 0.06 : Mv.sway_wind) * WIND;
  for (const [kind, i0, n, salt, top] of movers) {
    const dy = kind === 'ship' ? Math.sin(now / 900 + salt) * bob : 0, sway = kind === 'tree' ? lean + swing * (0.6 * Math.sin(now / 800 + salt) + 0.4 * Math.sin(now / 330 + salt * 2.3)) : 0;   // a lean with the wind, and a swing about it that the eye can see (Daniel, 2026-12-16: "I do not yet see trees moving")
    for (let i = i0; i < i0 + n; i++) {
      const b = dynBoxes[i], yc = (b[1] + b[4]) / 2, f = top > 0 ? Math.max(0, yc / top) : 0;
      vP.set((b[0] + b[3]) / 2 + sway * f * f * top, yc + dy, (b[2] + b[5]) / 2); vS.set(Math.max(1e-3, b[3] - b[0]), Math.max(1e-3, b[4] - b[1]), Math.max(1e-3, b[5] - b[2]));
      moverMesh.setMatrixAt(i, m4.compose(vP, q0, vS));
    }
  }
  moverMesh.instanceMatrix.needsUpdate = true;
}
/* Smoke and crews (docs/view/VISTA_PLAN.md, A3; the rules are those of the isometric page, docs/view/FX_PLAN.md stage 2).
   Smoke rises from the houses the server lists each turn as having made something over a fire: from the roof of a
   building of that trade if one stands near the house, else of the nearest roofed building; never from a ruin, a
   shell or a works. On the 1586 layer the burnt town smoulders for its first turns, with embers under the ash. At
   a works the server lists as busy (a turn of work paid, its materials in hand) there is dust at its foot and now
   and then a hammer's blow on the frame, a flash and a few pale chips; by day only, and not in a squall. All of it
   is small blocks, like the rest of the town: a puff grows as it rises and shrinks away at the end. ?smoke=0: none.
   Numbers and colours in voxels.json, weather.smoke. */
const FXS = fxOn('smoke');
const SMOKE_BY = {                                       // a building of the right trade, if one is near the house
  bread: ['panaderia'], molasses: ['trapiche'], rum: ['destileria'], quina_extract: ['botica'],
  smoked_fish: ['ahumadero', 'saladero', 'pesquera'], cured_meat: ['ahumadero', 'matadero'], sausages: ['ahumadero', 'matadero'],
  iron_ingots: ['fundicion'], tools: ['fundicion', 'taller'], gold_bar: ['fundicion', 'casa_moneda'], gold_coin: ['casa_moneda', 'fundicion'],
};
const NO_CHIMNEY = /^(muralla|baluarte|puerta|garita|torreon|castillo|iglesia|catedral|convento|fuente|pozo|cruz|rollo|puesto|barriles|cajas|fardos|sacos|ancla|canon|bateria|grua|cabria|muelle|farol|cerca|empalizada|solar|escombros|materiales|piedras|andamio|ruina|obra|boca|trinchera|tinas|secadero|horca|carreta|palma|arbusto|ceiba|cuartel|hospital|aduana|cabildo|palacio|casa_gobierno|mercado|tinglado|galeon|galera|balandra|bote|canoa|patache|barca|barco)/;
let fxMesh = null, emberMesh = null, smokeSrc = [], workSites = [], fxWarm = false, fxSeed = 12345;
const puffs = [], bits = [], fxCol = new THREE.Color();
const fxRand = () => (fxSeed = (fxSeed * 1664525 + 1013904223) >>> 0) / 4294967296;   // its own run of numbers, so a fixed picture comes out the same each time
function topOf(p) {                                                  // the highest block standing on a building's plot: where its smoke leaves it, where the frame is being raised
  if (p.fxTop) return p.fxTop;
  let best = null;
  for (const b of boxes) {
    const x = (b[0] + b[3]) / 2, z = (b[2] + b[5]) / 2;
    if (x < p.c || x > p.c + p.w || z < p.r || z > p.r + p.d) continue;
    if (!best || b[4] > best[1]) best = [x, b[4], z];
  }
  return (p.fxTop = best || [p.c + p.w / 2, 1, p.r + p.d / 2]);
}
function standsAt(x, z) {                                            // the top of whatever is built over one spot (the ground if nothing is): ash and embers sit on something, never in the air (Daniel, 2026-12-17: "cathedral has embers floating")
  let y = 0;
  for (const b of boxes) if (x >= b[0] && x <= b[3] && z >= b[2] && z <= b[5] && b[4] > y) y = b[4];
  return y;
}
function chimneyFor(c, r, good, taken) {
  const want = SMOKE_BY[good] || [], near = ((VOX.weather || {}).smoke || {}).near || 14;
  let best = null, bs = 1e9;
  for (const p of MAP.placements || []) {
    const sp = SPR[p.sprite];
    if (!sp || sp.kind === 'people' || p.ship || sp.kind === 'ships' || taken.has(p)) continue;
    if (p.stage && p.stage !== 'descuidada') continue;               // no fire in a ruin, a shell or a frame still being raised
    const d = Math.abs(p.c + p.w - c) + Math.abs(p.r + p.d - r), fits = want.some(w => p.sprite.startsWith(w));
    if (d > near * (fits ? 3 : 2)) continue;                         // a bakery a street further off still wins over a house next door
    if (!fits && NO_CHIMNEY.test(p.sprite)) continue;
    const score = d - (fits ? near : 0);
    if (score < bs) { bs = score; best = p; }
  }
  return best;
}
/* The plumes and the crews are worked out a little at a time (studio QA of C2, finding 1: placed in one frame after a
   1586 redraw it held the picture 20 to 127 ms): fxMaker yields between pieces; setFx runs it through at once (fixed
   pictures), spreadFx over frames, about fx_frame_ms of work each, and puts the new lists in only when done. */
function setFx(s) { const it = fxMaker(s); while (!it.next().done); }
let fxRun = 0;
async function spreadFx(s) {
  if (SHOT || SHEET) return setFx(s);
  const mine = ++fxRun, it = fxMaker(s), budget = ((VOX.weather || {}).smoke || {}).fx_frame_ms || 5;
  let ms = 0;
  for (;;) {
    const t = performance.now(); let done = false;
    while (!(done = it.next().done) && performance.now() - t < budget);
    ms += performance.now() - t;
    if (done || mine !== fxRun) { if (window.__rebuild) window.__rebuild.fx = Math.round(ms); return; }   // a newer turn's run takes over
    await new Promise(r => requestAnimationFrame(r));
  }
}
function* fxMaker(s) {
  const K = (VOX.weather || {}).smoke || {};
  const old = new Map(workSites.map(w => [w.key, w])), had = new Map(smokeSrc.map(q => [q.key, q.acc]));
  const smokeSrcN = [], workSitesN = [];
  if (!FXS || SHEET || !MAP || !s) { smokeSrc = smokeSrcN; workSites = workSitesN; return; }
  const taken = new Set();
  for (const sm of s.smoke || []) {
    yield;
    const a = actors.get(sm.name);
    if (!a || !a.home) continue;
    const p = chimneyFor(a.home[0], a.home[1], sm.good, taken);
    if (!p) continue;                                                // no roof near (a kiln out in the fields): no smoke from bare ground
    taken.add(p);
    const t = topOf(p), key = 'c' + p.c + ',' + p.r;
    smokeSrcN.push({ key, x: t[0], y: t[1], z: t[2], n: sm.n || 0.5, tone: sm.tone === 'pale' ? 'pale' : 'dark', acc: had.has(key) ? had.get(key) : fxRand() });
  }
  const left = s.year ? Math.max(0, 1 - (Math.max(1, s.turn || 0) - 1) / (K.smoulder_turns || 4)) : 0;   // the 1586 fire, dying down
  if (left > 0) {
    let k = 0;
    for (const p of MAP.placements || []) {
      if (p.stage !== 'chamuscada' && p.stage !== 'en_ruinas') continue;
      yield;
      const big = p.w * p.d >= 20;                                   // a church or a great house: it always smokes, from several places
      if ((!big && (hash('ash' + p.c + ',' + p.r) % 100) >= (K.smoulder_share == null ? 45 : K.smoulder_share * 100)) || k >= (K.smoulder_max || 110)) continue;
      const m = big ? Math.min(3, 1 + Math.floor(p.w * p.d / 30)) : 1, t = topOf(p);
      for (let j = 0; j < m; j++, k++) {
        const f = m > 1 ? 0.25 + 0.5 * j / (m - 1) : 0.5, key = 'a' + p.c + ',' + p.r + ',' + j;
        const sx = m > 1 ? p.c + p.w * f : t[0], sz = m > 1 ? p.r + p.d * (1 - f) : t[2];
        smokeSrcN.push({ key, x: sx, y: m > 1 ? standsAt(sx, sz) : t[1], z: sz, n: 0.35 + 0.4 * left, tone: 'ash', smoulder: true, glow: left, acc: had.has(key) ? had.get(key) : fxRand() });
      }
    }
  }
  const want = new Set((s.works_busy || []).map(([c, r, w, d]) => (c + w) + ',' + (r + d)));
  for (const p of MAP.placements || []) {                            // a site still at work keeps its count from one turn to the next
    const key = (p.c + p.w) + ',' + (p.r + p.d);
    if (p.stage !== 'en_obra' || !want.has(key)) continue;
    const prev = old.get(key);
    workSitesN.push(prev ? Object.assign(prev, { p, top: topOf(p) }) : { key, p, top: topOf(p), dust: fxRand(), blow: 0.5 + 2.5 * fxRand() });
  }
  smokeSrc = smokeSrcN; workSites = workSitesN;
}
function stepFx(dt, now) {
  const K = (VOX.weather || {}).smoke || {}, max = K.max || 900, ashMax = K.ash_max || 700, drift = (K.drift == null ? 0.25 : K.drift) + (K.drift_wind == null ? 0.9 : K.drift_wind) * WIND;
  const size = K.size == null ? 1 : K.size, rise = K.rise == null ? 0.8 : K.rise;
  const reach = Math.max(45, camera.position.distanceTo(controls.target) * 1.1), tx = controls.target.x, tz = controls.target.z;
  for (const s of smokeSrc) {
    if (s.smoulder && Math.abs(s.x - tx) + Math.abs(s.z - tz) > reach * 1.4) continue;   // a ruin far from what the eye looks at puffs nothing, so those in view have their share
    s.acc += dt * (s.smoulder ? 2 + 2.5 * s.n : 1.2 + 3 * s.n);      // ash comes thick and low: a ruin smokes all over, a chimney in a line
    while (s.acc >= 1 && puffs.length < (s.smoulder ? ashMax : max + ashMax)) {
      s.acc -= 1;
      puffs.push({ x: s.x + (fxRand() - 0.5) * 0.08, y: s.y, z: s.z + (fxRand() - 0.5) * 0.08, age: 0, life: (s.smoulder ? 6 : 7) + 5 * s.n + fxRand() * 2,
        r0: (0.08 + 0.04 * s.n) * size, r1: ((s.smoulder ? 0.22 : 0.26) + (s.smoulder ? 0.22 : 0.28) * s.n) * (0.8 + 0.4 * fxRand()) * size, tone: s.tone,
        vx: (fxRand() - 0.5) * 0.25, vz: (fxRand() - 0.5) * 0.25, rise: rise * (s.smoulder ? 0.55 + 0.4 * fxRand() : 1 + 0.45 * fxRand()), wob: fxRand() * 6.28 });
    }
    if (s.acc > 1) s.acc = 1;
  }
  for (let i = puffs.length - 1; i >= 0; i--) {
    const q = puffs[i]; q.age += dt;
    const k = q.age / q.life;
    if (k >= 1) { puffs[i] = puffs[puffs.length - 1]; puffs.pop(); continue; }
    q.y += dt * q.rise * (1 - 0.5 * k);                              // it rises, slower as it cools
    q.x += dt * (drift * (0.25 + k) + q.vx * k) + Math.sin(now / 700 + q.wob) * dt * 0.08; q.z += dt * (drift * 0.4 * (0.25 + k) + q.vz * k);
  }
  const day = DAYP > 0.08 && DAYP < 0.82 && RAIN < 0.35, W = K.works || {}, cap = W.max || 620;   // crews stop at dusk and for a squall
  for (const w of workSites) {
    if (!day) continue;
    const p = w.p;
    w.dust += dt * (W.dust_rate == null ? 2.6 : W.dust_rate);
    while (w.dust >= 1 && bits.length < cap) {
      w.dust -= 1;
      const front = fxRand() < p.w / (p.w + p.d), u = 0.1 + 0.8 * fxRand();   // at its foot, on the two sides the eye sees
      bits.push({ x: front ? p.c + p.w * u : p.c + p.w + 0.05, y: 0.06, z: front ? p.r + p.d + 0.05 : p.r + p.d * u, vx: (fxRand() - 0.5) * 0.25 + drift * 0.5, vy: 0.1 + 0.08 * fxRand(), vz: (fxRand() - 0.5) * 0.25, g: 0,
        age: 0, life: 2.5 + 2 * fxRand(), r0: 0.08, r1: 0.24 + 0.16 * fxRand(), tone: 'dust' });
    }
    if (w.dust > 1) w.dust = 1;
    w.blow -= dt;
    if (w.blow <= 0 && bits.length < cap - 8) {                      // a blow of the hammer somewhere on the frame
      w.blow = 0.8 + 1.2 * fxRand();
      const x = p.c + p.w * (0.15 + 0.7 * fxRand()), z = p.r + p.d * (0.15 + 0.7 * fxRand()), y = w.top[1] * (0.6 + 0.4 * fxRand());
      bits.push({ x, y, z, vx: 0, vy: 0, vz: 0, g: 0, age: 0, life: 0.15, r0: 0.2, r1: 0.2, tone: 'flash' });
      for (let n = 4 + Math.floor(3 * fxRand()), j = 0; j < n; j++)
        bits.push({ x, y, z, vx: (fxRand() - 0.5) * 1.3, vy: 0.7 + 0.9 * fxRand(), vz: (fxRand() - 0.5) * 1.3, g: 3.2, age: 0, life: 0.9 + 0.4 * fxRand(), r0: 0.06, r1: 0.06, tone: 'chip' + (j % 3) });
    }
  }
  for (let i = bits.length - 1; i >= 0; i--) {
    const q = bits[i]; q.age += dt;
    if (q.age >= q.life) { bits[i] = bits[bits.length - 1]; bits.pop(); continue; }
    if (q.drag) { const f = Math.exp(-q.drag * dt); q.vx = q.wx + (q.vx - q.wx) * f; q.vz = q.wz + (q.vz - q.wz) * f; }   // a gun's smoke bursts out, then hangs and goes with the wind
    q.vy -= q.g * dt; q.x += q.vx * dt; q.y = Math.max(0.03, q.y + q.vy * dt); q.z += q.vz * dt;
  }
}
function updateFx(dt, now) {
  if (SHEET || (!FXS && !bits.length && !(fxMesh && fxMesh.count))) return;   // with smoke=0 the chimneys and crews have no sources (setFx), but a salute's gun smoke still draws (studio QA, 2026-12-17)
  const K = (VOX.weather || {}).smoke || {}, cap = (K.max || 900) + (K.ash_max || 700) + ((K.works || {}).max || 620);
  if (!fxMesh) {
    fxMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ transparent: true, opacity: K.opacity == null ? 0.62 : K.opacity, depthWrite: false }), cap);
    fxMesh.frustumCulled = false; fxMesh.setColorAt(0, fxCol.set('#ffffff')); fxMesh.count = 0; scene.add(fxMesh);   // the colours are made before the first frame, or the shader is built without them and every block is white
    emberMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), new THREE.MeshBasicMaterial({ color: K.ember || '#ff8a3a', fog: false }), 130);
    emberMesh.frustumCulled = false; emberMesh.count = 0; scene.add(emberMesh);
  }
  if (!SHOT) stepFx(dt, now);
  else if (!fxWarm && smokeSrc.length + workSites.length) { fxWarm = true; for (let i = 0; i < 160; i++) stepFx(0.1, i * 100); }   // a fixed picture is paused: the plumes are grown once, then held
  const C = K.colours || {}, col = { dark: C.dark || '#4c4644', pale: C.pale || '#b8babf', ash: C.ash || '#807a76', dust: C.dust || '#e2d4b6', flash: C.flash || '#fffdf0', chip0: '#f3e2b4', chip1: '#e6c98e', chip2: '#fff3d0', gun: C.gun || '#ecebe5' };
  let n = 0;
  for (const q of puffs) {
    if (n >= cap) break;
    const k = q.age / q.life, sz = Math.max(0.001, (q.r0 + (q.r1 - q.r0) * Math.sqrt(k)) * (k > 0.6 ? (1 - k) / 0.4 : 1));   // no fading by block: it shrinks away
    vP.set(q.x, q.y + sz / 2, q.z); vS.set(sz, sz, sz); fxMesh.setMatrixAt(n, m4.compose(vP, q0, vS)); fxMesh.setColorAt(n++, fxCol.set(col[q.tone]));
  }
  for (const q of bits) {
    if (n >= cap) break;
    const k = q.age / q.life, sz = Math.max(0.001, (q.r0 + (q.r1 - q.r0) * Math.sqrt(k)) * ((q.tone === 'dust' || q.tone === 'gun') && k > 0.5 ? (1 - k) / 0.5 : 1));
    vP.set(q.x, q.y + sz / 2, q.z); vS.set(sz, sz, sz); fxMesh.setMatrixAt(n, m4.compose(vP, q0, vS)); fxMesh.setColorAt(n++, fxCol.set(col[q.tone] || col.dust));
  }
  fxMesh.count = n; fxMesh.instanceMatrix.needsUpdate = true; if (fxMesh.instanceColor) fxMesh.instanceColor.needsUpdate = true;
  fxMesh.material.color.setScalar(1 - 0.6 * NIGHT);                  // unlit, so the night has to be told to it
  let e = 0;
  if (camera.position.distanceTo(controls.target) < (K.ember_far || 170)) for (const s of smokeSrc) {   // embers under the ash, flickering; from far off too small to see
    if (!s.glow || e >= 130) continue;
    const f = Math.max(0.05, s.glow * (0.6 + 0.4 * Math.sin(now / 180 + s.z * 3.7) * Math.sin(now / 470 + s.x))), sz = (K.ember_size || 0.22) * f;
    vP.set(s.x, s.y + sz * 0.3, s.z); vS.set(sz * 1.6, sz * 0.6, sz * 1.6); emberMesh.setMatrixAt(e++, m4.compose(vP, q0, vS));   // lying on what it burns (the call had slipped into this comment: no ember was ever drawn, studio QA 2026-12-17)
  }
  emberMesh.count = e; emberMesh.instanceMatrix.needsUpdate = true;
  window.__fx = { puffs: n, embers: e, smouldering: smokeSrc.filter(q => q.glow).length };   // for tools and QA; changes nothing
}
function updateSplashes(now) {                                      // where the rain lands: on the ground a small pale square that opens and is gone; on the sea a ring that opens and fades (A5)
  const R = (VOX.weather || {}).rain || {}, want = R.splashes == null ? 500 : R.splashes;
  if (!splashMesh) {
    for (let k = 0; k < want; k++) splashes.push([Math.random(), Math.random(), Math.random(), 0.7 + Math.random() * 0.6]);
    splashMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.01, 1), new THREE.MeshBasicMaterial({ color: R.color || '#dfe8f2', transparent: true, opacity: 0.45, depthWrite: false }), Math.max(1, want));
    splashMesh.frustumCulled = false; scene.add(splashMesh);
    ringMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.01, 1), new THREE.MeshBasicMaterial({ color: R.color || '#dfe8f2', transparent: true, opacity: 0.45, depthWrite: false }), Math.max(1, want * 4));
    ringMesh.frustumCulled = false; scene.add(ringMesh);
  }
  splashMesh.visible = ringMesh.visible = RAIN > 0.05; splashMesh.material.opacity = 0.45 * (1 - 0.75 * NIGHT); ringMesh.material.opacity = (R.ring_opacity == null ? 0.55 : R.ring_opacity) * (1 - 0.75 * NIGHT);
  if (!splashMesh.visible) return;
  const show = Math.max(1, Math.floor(splashes.length * RAIN)), dist = camera.position.distanceTo(controls.target), S = Math.max(10, Math.min(90, dist * 1.1)), gx = controls.target.x, gz = controls.target.z;
  const sea = (VOX.ground['0'] || [0, -1])[1] * B + 0.014, size = (R.splash == null ? 0.16 : R.splash) * Math.max(1, S / 40), ring = (R.ring == null ? 0.3 : R.ring) * Math.max(1, S / 40);
  let n = 0, m = 0;
  for (let i = 0; i < show; i++) {
    const P = splashes[i], u = ((now / 420) * P[3] + P[2]) % 1, x = gx + ((P[0] * S - gx) % S + S) % S - S / 2, z = gz + ((P[1] * S - gz) % S + S) % S - S / 2;
    const wet = x < 0 || z < 0 || x >= COLS || z >= ROWS || tileAt(Math.floor(x), Math.floor(z)) === T.WATER;
    if (wet) {                                                       // a ring of four thin bars, opening, thinning as it goes
      const h = ring * (0.15 + 0.85 * u), w = Math.max(0.004, ring * 0.16 * (1 - u));
      for (const [ox, oz, sx, sz] of [[0, -h, 2 * h + w, w], [0, h, 2 * h + w, w], [-h, 0, w, 2 * h], [h, 0, w, 2 * h]]) { vP.set(x + ox, sea, z + oz); vS.set(sx, 1, sz); ringMesh.setMatrixAt(m++, m4.compose(vP, q0, vS)); }
    } else { const k = Math.max(0.001, size * u * (1 - u) * 4); vP.set(x, 0.03, z); vS.set(k, 1, k); splashMesh.setMatrixAt(n++, m4.compose(vP, q0, vS)); }
  }
  splashMesh.count = n; splashMesh.instanceMatrix.needsUpdate = true; ringMesh.count = m; ringMesh.instanceMatrix.needsUpdate = true;
}
/* Boats (docs/view/VISTA_PLAN.md, A5; the isometric page's rules, docs/view/FX_PLAN.md stage 2). A few small boats (two canoes,
   a fishing boat, a rowing boat) cross the bay near the town from one patch of open water to another and wait
   between; at dusk and in a squall each goes back to a mooring of its own off the docks and waits there till morning
   or the rain's end, a lantern lit at its stern by night. On a turn when fleets come home (spectate.py _crowd) a ship
   sails in from the open sea beyond the map's edge, bow first, to a berth off the docks, a galleon for a big fleet and
   a patache for a small one; a while later she sails out the way she came. Anything moving leaves a wake that spreads
   and fades; a squall's drops ring the sea. A boat keeps to open water three tiles off the land, off the piers and
   the ships moored there, four off a bridge, and off another boat; a ship keeps six off the land and the course in
   and the berths are kept clear of the small boats' moorings. Only on a plan map. ?boats=0: none; ?ship=1 (or 2): a
   ship comes in now (in a fixed shot, already at her berth). Numbers in voxels.json weather.boats, colours in ships. */
const BOATS_ON = fxOn('boats');
const boatRand = rng(1586);                                          // its own run of numbers: the boats start in the same places every load
let saluteShip = null, salutePending = null, saluteAsked = 0;   // the ship the salute is from; the one whose ask waits on the ambience
const gunsDue = [];
let bay = null, lastShipTurn = null, boatMesh = null, wakeMesh = null, boatLampMesh = null, boatPoolMesh = null, ringMesh = null, boatCheckAt = 0;
const boats = [], wakes = [];
const bq = new THREE.Quaternion(), bE = new THREE.Euler(), bV = new THREE.Vector3(), boatCol = new THREE.Color();
const BK = () => (VOX.weather || {}).boats || {};
function boatModel(kind, crew) {                                     // boxes in the boat's own frame: x along her length, the bow at +x; y up from the water; z across
  // One model per kind, for a ship placed on the map and for one that sails, so the two always match (Daniel, 2026-12-17:
  // "boats look too small compared to previous ones need lots of work"). Sized from the kind's own sprite, as every
  // building is: its length and beam from ships.kinds (else its footprint), its masts as tall as its sprite.
  // The look follows the approved art (static/ships/*.png). crew: a man aboard the small boats that are under way.
  const S = VOX.ships, base = kind === 'galeon_anclado' || kind === 'barco_pirata' ? 'galeon' : kind, sp = SPR[kind] || SPR[base] || {}, fp = sp.footprint || [2, 1];
  const D = ((S.kinds || {})[base]) || {}, L = D.length || fp[0] * 0.95, W = D.beam || Math.min(1.4, fp[1] * 0.7), fb = D.freeboard || 0.3, dr = 0.18;
  const top = Math.max(fb + 0.6, sp.h ? heightOf({ scale: 1 }, sp) : 2), h = L / 2, o = [], put = (x0, y0, z0, x1, y1, z1, c, t) => o.push([x0, y0, z0, x1, y1, z1, c, t || 0]);
  const sides = (x0, x1, y0, y1, w, c, t) => { put(x0, y0, -w, x1, y1, -w + 0.05, c, t); put(x0, y0, w - 0.05, x1, y1, w, c, t); };   // a pair of thin walls along both sides
  const solid = (c) => {                                             // a ship's hull: fuller above the water, narrowing to the bow in steps, a flat transom
    put(-h + L * 0.1, -dr, -W * 0.42, h - L * 0.2, fb * 0.45, W * 0.42, c, -0.04);
    put(-h + L * 0.04, fb * 0.45, -W / 2, h - L * 0.2, fb, W / 2, c);
    put(h - L * 0.2, -dr * 0.6, -W * 0.36, h - L * 0.1, fb, W * 0.36, c, 0.02);
    put(h - L * 0.1, 0, -W * 0.18, h, fb * 1.1, W * 0.18, c, 0.04);
    put(-h, fb * 0.1, -W * 0.45, -h + L * 0.04, fb, W * 0.45, c, -0.02);
  };
  const open = (c, pointed) => {                                     // an open boat: a floor, two sides, closed ends (pointed at both for a canoe), the seats across
    const e = pointed ? L * 0.16 : L * 0.12, t = 0.05;
    put(-h + e, -dr * 0.6, -W * 0.4, h - e, fb * 0.35, W * 0.4, c, -0.05);
    put(-h + e, fb * 0.3, -W / 2 + t, h - e, fb * 0.36, W / 2 - t, S.inside || c, 0.02);
    sides(-h + e, h - e, fb * 0.3, fb, W / 2, c);
    put(h - e, -dr * 0.4, -W * 0.3, h - e * 0.45, fb, W * 0.3, c, 0.03); put(h - e * 0.45, 0, -W * 0.12, h, fb * 1.15, W * 0.12, c, 0.05);
    if (pointed) { put(-h + e * 0.45, -dr * 0.4, -W * 0.3, -h + e, fb, W * 0.3, c, 0.03); put(-h, 0, -W * 0.12, -h + e * 0.45, fb * 1.15, W * 0.12, c, 0.05); }
    else put(-h, 0, -W * 0.36, -h + e, fb, W * 0.36, c, -0.02);
    put(-h + e, fb - 0.02, -W / 2 - 0.01, h - e, fb + 0.02, -W / 2 + 0.06, c, -0.08); put(-h + e, fb - 0.02, W / 2 - 0.06, h - e, fb + 0.02, W / 2 + 0.01, c, -0.08);   // the gunwale, darker
  };
  const seat = (x) => put(x - 0.05, fb * 0.55, -W / 2 + 0.05, x + 0.05, fb * 0.7, W / 2 - 0.05, S.deck, 0.04);
  const mast = (x, y0, y1, w) => { w = w || 0.045; put(x - w, y0, -w, x + w, y1, w, S.mast); };
  const yard = (x, y, w) => put(x - 0.025, y, -w, x + 0.025, y + 0.045, w, S.mast, 0.05);
  const square = (x, y0, y1, w, c) => {                              // a square sail across her, bellied forward, its yard above
    put(x + 0.04, y0, -w, x + 0.07, y1, w, c || S.sail); put(x + 0.07, y0 + (y1 - y0) * 0.15, -w * 0.7, x + 0.12, y1 - (y1 - y0) * 0.15, w * 0.7, c || S.sail, -0.03);
    yard(x, y1, w + 0.1);
  };
  const furled = (x, y, w) => { put(x - 0.05, y - 0.07, -w, x + 0.05, y, w, S.sail, -0.06); yard(x, y, w + 0.1); };   // a sail rolled up on its yard
  const lateen = (x0, x1, y0, y1, c) => { const n = 4; for (let k = 0; k < n; k++) { const a = k / n, b = (k + 1) / n; put(x0 + (x1 - x0) * a * 0.55, y0 + (y1 - y0) * a, -0.025, x1 - (x1 - x0) * a * 0.25, y0 + (y1 - y0) * b, 0.025, c || S.sail, -k * 0.015); } };   // a triangle, in steps
  const person = (x, y, c) => { put(x - 0.07, y, -0.08, x + 0.07, y + 0.2, 0.08, c || S.cloth); put(x - 0.055, y + 0.2, -0.055, x + 0.055, y + 0.3, 0.055, S.skin); };
  const post = (x, y) => { put(x - 0.02, y, -0.02, x + 0.02, y + 0.3, 0.02, S.mast); return [x, y + 0.35, 0]; };   // a short post, its lantern on top
  const burgundy = (xm, top, k) => {                                // the Cross of Burgundy at a masthead, as on the governor's houses and the castle (Daniel, 2026-12-18: "need cross burgundy everywhere"; the patache and the balandra too, studio QA of B7, finding 6)
    put(xm - 0.01, top, -0.01, xm + 0.01, top + 0.1 * k, 0.01, S.mast); const fy = top + 0.08 * k, fh = 0.32 * k;
    put(xm + 0.01, fy - fh, -0.012, xm + 0.5 * k, fy, 0.012, S.flag || '#f3efe4');                                       // the white field
    for (let i = 0; i < 6; i++) {                                                                                          // the red saltire, a step at a time down both diagonals
      const a = xm + 0.03 * k + i * 0.075 * k, h = fh / 6;
      put(a, fy - (i + 1) * h, -0.016, a + 0.075 * k, fy - i * h, 0.016, S.flag_cross || '#b3262b');
      put(a, fy - fh + i * h, -0.016, a + 0.075 * k, fy - fh + (i + 1) * h, 0.016, S.flag_cross || '#b3262b');
    }
  };
  let lamp, ship = false;
  if (base === 'galeon') {
    ship = true; const furl = kind === 'galeon_anclado', sail = kind === 'barco_pirata' ? (S.sail_dark || '#3a3532') : S.sail;
    solid(S.hull);
    put(-h + L * 0.1, fb * 0.5, -W / 2 - 0.012, h - L * 0.2, fb * 0.6, W / 2 + 0.012, S.dark);                          // the wale
    put(-0.3, fb * 0.72, -W / 2 - 0.014, h - L * 0.2, fb, W / 2 + 0.014, S.red);                                        // the red band forward, as in the art
    for (let k = 0; k < 5; k++) { const x = -h + L * 0.3 + k * L * 0.12; put(x, fb * 0.25, -W / 2 - 0.02, x + 0.1, fb * 0.38, W / 2 + 0.02, S.dark, -0.05); }   // gunports
    put(-h + L * 0.04, fb, -W / 2 + 0.05, h - L * 0.18, fb + 0.03, W / 2 - 0.05, S.deck);
    sides(-h + L * 0.3, h - L * 0.2, fb, fb + 0.12, W / 2, S.hull, 0.03);
    put(0.35, fb + 0.03, -0.18, 0.7, fb + 0.06, 0.18, S.grate); put(-0.45, fb + 0.03, -0.15, -0.15, fb + 0.06, 0.15, S.grate);   // hatches
    const c1 = L * 0.3, c2 = L * 0.16, t1 = 0.4, t2 = 0.3;                // the sterncastle in two tiers, grey rails round each
    put(-h, fb, -W * 0.48, -h + c1, fb + t1, W * 0.48, S.hull, 0.04); put(-h, fb + t1, -W * 0.45, -h + c2, fb + t1 + t2, W * 0.45, S.hull, 0.07);
    put(-h + c1 - 0.02, fb + 0.02, -0.12, -h + c1 + 0.01, fb + 0.26, 0.12, S.glass);                                         // the door to the waist
    sides(-h + c2, -h + c1, fb + t1, fb + t1 + 0.1, W * 0.48, S.rail); put(-h + c1 - 0.04, fb + t1, -W * 0.48, -h + c1, fb + t1 + 0.1, W * 0.48, S.rail);
    sides(-h, -h + c2, fb + t1 + t2, fb + t1 + t2 + 0.1, W * 0.45, S.rail); put(-h, fb + t1 + t2, -W * 0.45, -h + 0.04, fb + t1 + t2 + 0.1, W * 0.45, S.rail);
    for (const x of [-h + c1 * 0.35, -h + c1 * 0.7]) for (const z of [-1, 1]) put(x - 0.06, fb + 0.12, z * (W * 0.48 + 0.012) - 0.01, x + 0.06, fb + 0.28, z * (W * 0.48 + 0.012) + 0.01, S.glass);   // windows on her sides
    for (const z of [-0.22, 0.22]) put(-h - 0.012, fb + 0.16, z - 0.07, -h, fb + 0.32, z + 0.07, S.glass);                   // and astern
    put(-h - 0.14, fb + 0.06, -W * 0.38, -h, fb + 0.09, W * 0.38, S.deck); put(-h - 0.14, fb + 0.09, -W * 0.38, -h - 0.11, fb + 0.18, W * 0.38, S.rail);   // the stern gallery
    put(h - L * 0.3, fb, -W * 0.4, h - L * 0.12, fb + 0.25, W * 0.4, S.hull, 0.05); put(h - L * 0.3, fb + 0.25, -W * 0.4, h - L * 0.27, fb + 0.33, W * 0.4, S.rail);   // the forecastle
    put(h - 0.1, fb + 0.05, -0.035, h + 0.45, fb + 0.12, 0.035, S.mast); put(h + 0.4, fb + 0.12, -0.03, h + 0.85, fb + 0.2, 0.03, S.mast);   // the bowsprit, rising
    const xm = -0.05, xf = h - L * 0.24, xz = -h + c2 * 0.55;
    mast(xm, fb, top, 0.06); mast(xf, fb, top * 0.86, 0.05); mast(xz, fb + t1 + t2, top * 0.72, 0.04);
    put(xm - 0.13, top * 0.6, -0.13, xm + 0.13, top * 0.6 + 0.1, 0.13, S.mast, 0.06); put(xf - 0.11, top * 0.52, -0.11, xf + 0.11, top * 0.52 + 0.09, 0.11, S.mast, 0.06);   // the tops
    if (furl) { furled(xm, top * 0.55, W * 0.62); furled(xm, top * 0.85, W * 0.45); furled(xf, top * 0.48, W * 0.55); furled(xf, top * 0.76, W * 0.4); put(xz - 0.5, top * 0.45, -0.03, xz + 0.3, top * 0.5, 0.03, S.sail, -0.06); put(h + 0.55, fb + 0.06, -0.25, h + 0.62, fb + 0.12, 0.25, S.sail, -0.06); }
    else {
      square(xm, fb + 0.55, top * 0.57, W * 0.62, sail); square(xm, top * 0.64, top * 0.87, W * 0.45, sail);
      square(xf, fb + 0.5, top * 0.5, W * 0.55, sail); square(xf, top * 0.57, top * 0.77, W * 0.38, sail);
      lateen(xz - 0.6, xz + 0.35, fb + t1 + t2 + 0.15, top * 0.7, sail);
      put(h + 0.5, fb - 0.15, -W * 0.3, h + 0.54, fb + 0.2, W * 0.3, sail); yard(h + 0.52, fb + 0.2, W * 0.34);   // the spritsail under the bowsprit
    }
    if (kind === 'barco_pirata') { put(xm - 0.01, top, -0.01, xm + 0.01, top + 0.1, 0.01, S.mast); put(xm + 0.01, top + 0.08 - 0.32, -0.012, xm + 0.5, top + 0.08, 0.012, S.flag_pirate || '#1d1b1a'); }   // a pirate's flag is black, as its picture
    else burgundy(xm, top, 1);
    lamp = [-h - 0.08, fb + t1 + t2 + 0.25, 0]; put(-h - 0.1, fb + t1 + t2, -0.02, -h - 0.06, fb + t1 + t2 + 0.2, 0.02, S.mast);
  } else if (base === 'patache' || base === 'balandra') {
    ship = true; const one = base === 'balandra';
    solid(S.hull);
    put(-h + L * 0.04, fb * 0.7, -W / 2 - 0.012, h - L * 0.2, fb, W / 2 + 0.012, S.gold);                              // her ochre band
    put(-h + L * 0.04, fb, -W / 2 + 0.05, h - L * 0.18, fb + 0.03, W / 2 - 0.05, S.deck);
    sides(-h + L * 0.25, h - L * 0.2, fb, fb + 0.1, W / 2, S.hull, 0.03);
    put(-h, fb, -W * 0.47, -h + L * 0.25, fb + 0.28, W * 0.47, S.gold, -0.04); sides(-h, -h + L * 0.25, fb + 0.28, fb + 0.36, W * 0.47, S.hull, 0.03);   // a low sterncastle
    for (const z of [-1, 1]) put(-h + 0.15, fb + 0.08, z * (W * 0.47 + 0.012) - 0.01, -h + 0.27, fb + 0.2, z * (W * 0.47 + 0.012) + 0.01, S.glass);
    put(h - 0.1, fb + 0.04, -0.03, h + 0.55, fb + 0.12, 0.03, S.mast);
    if (one) { mast(0.15, fb, top, 0.05); lateen(-h + 0.25, 0.12, fb + 0.25, top * 0.85, S.sail_tan); lateen(0.2, h + 0.5, fb + 0.15, top * 0.7, S.sail_tan); burgundy(0.15, top, 0.8); }
    else {
      const xa = -0.35, xf = 0.55;
      mast(xa, fb, top * 0.95, 0.045); lateen(xa - 0.75, xa + 0.15, fb + 0.3, top * 0.92, S.sail_tan);
      mast(xf, fb, top, 0.05); put(xf - 0.1, top * 0.74, -0.1, xf + 0.1, top * 0.74 + 0.08, 0.1, S.mast, 0.06);
      square(xf, fb + 0.35, top * 0.7, W * 0.6, S.sail_tan); lateen(xf + 0.2, h + 0.5, fb + 0.1, top * 0.62, S.sail_tan);   // a square sail, and a jib to the bowsprit
      burgundy(xf, top, 0.8);
    }
    lamp = [-h - 0.04, fb + 0.6, 0]; put(-h - 0.06, fb + 0.28, -0.02, -h - 0.02, fb + 0.55, 0.02, S.mast);
  } else if (base === 'barca_pesca') {
    open(S.boat); seat(-0.1); seat(0.35);
    mast(0.3, fb * 0.35, top, 0.035);                                // a bare mast, the sail down
    put(-h + L * 0.13, fb * 0.36, -W * 0.32, -h + L * 0.4, fb * 0.36 + 0.14, W * 0.32, S.net); put(-h + L * 0.17, fb * 0.36 + 0.14, -W * 0.22, -h + L * 0.34, fb * 0.36 + 0.22, W * 0.22, S.net, 0.05);   // the net in a heap
    person(h - L * 0.26, fb * 0.36);
    lamp = post(-h + L * 0.1, fb);
  } else if (base === 'bote') {
    open(S.boat); seat(-0.22); seat(0.05); seat(0.3);
    for (const x of [-0.05, 0.18]) { put(x - 0.02, fb + 0.01, 0, x + 0.02, fb + 0.04, W / 2 + 0.45, S.mast); put(x - 0.05, fb - 0.04, W / 2 + 0.3, x + 0.05, fb, W / 2 + 0.47, S.mast, 0.04); }   // the oars out over one side, as in the art
    if (crew) person(0.05, fb * 0.36, S.cloth);
    lamp = post(-h + 0.12, fb);
  } else {
    open(S.canoe, true); seat(-0.35); seat(0.35);
    put(-0.15, fb + 0.01, -0.02, -0.11, fb + 0.04, W / 2 + 0.45, S.mast); put(-0.19, fb - 0.04, W / 2 + 0.3, -0.07, fb, W / 2 + 0.5, S.mast, 0.04);   // a paddle over each side
    put(0.15, fb + 0.01, -W / 2 - 0.45, 0.19, fb + 0.04, 0.02, S.mast); put(0.11, fb - 0.04, -W / 2 - 0.5, 0.23, fb, -W / 2 - 0.3, S.mast, 0.04);
    if (crew) person(-0.1, fb * 0.36, S.skin);
    lamp = post(-h + L * 0.18, fb * 0.36);
  }
  return { kind, L, W, boxes: o, lamp, ship };
}
function bayGrid(N) { return new Uint8Array(N); }
let ssSeen = null, ssPrev = null, ssQ = null, ssGen = 0;
function seaSearch(from, to, grid, near) {                            // breadth-first over open water: the path to `to`, or (near) the first open tile of grid
  const N = COLS * ROWS;                                             // its arrays kept from one search to the next, a tile counted seen by the search's number (it made two of the map's size afresh each time, and with the neighbours' loop a search across the bay took up to 76 ms in a frame: plan C3); the same order of search, so the same path
  if (!ssSeen || ssSeen.length !== N) { ssSeen = new Int32Array(N); ssPrev = new Int32Array(N); ssQ = new Int32Array(N); ssGen = 0; }
  if (++ssGen > 2e9) { ssSeen.fill(0); ssGen = 1; }
  const seen = ssSeen, prev = ssPrev, q = ssQ, G = ssGen, f0 = from[0], f1 = from[1], lim = near ? near * 2 : 0;
  const s = f1 * COLS + f0, g = to ? to[1] * COLS + to[0] : -1;
  let qh = 0, qt = 0; q[qt++] = s; prev[s] = s; seen[s] = G;
  const visit = (cur, nc, nr) => {
    if (nc < 0 || nr < 0 || nc >= COLS || nr >= ROWS) return;
    const n = nr * COLS + nc;
    if (seen[n] === G) return;
    if (!near && !grid[n]) return;
    if (near && Math.abs(nc - f0) + Math.abs(nr - f1) > lim) return;
    seen[n] = G; prev[n] = cur; q[qt++] = n;
  };
  while (qh < qt) {
    const cur = q[qh++], cc = cur % COLS, cr = (cur / COLS) | 0;
    if (near && grid[cur]) return [cc, cr];
    if (cur === g) break;
    visit(cur, cc + 1, cr); visit(cur, cc, cr + 1); visit(cur, cc - 1, cr); visit(cur, cc, cr - 1);   // DIRS4's order
  }
  if (near || g < 0 || seen[g] !== G) return null;
  const path = [];
  for (let cur = g; cur !== s; cur = prev[cur]) path.push([cur % COLS, (cur / COLS) | 0]);
  return path.reverse();
}
function straighten(from, path, grid) {                              // cut the grid's corners wherever a straight line stays on open water
  if (path.length < 3) return path;
  const clear = (a, b) => { const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 2);
    for (let k = 1; k < n; k++) { const c = Math.round(a[0] + (b[0] - a[0]) * k / n), r = Math.round(a[1] + (b[1] - a[1]) * k / n); if (c < 0 || r < 0 || c >= COLS || r >= ROWS || !grid[r * COLS + c]) return false; }
    return true; };
  const out = []; let at = from, i = 0;
  while (i < path.length) {
    let j = Math.min(path.length - 1, i + 40);
    while (j > i && !clear(at, path[j])) j--;
    out.push(path[j]); at = path[j]; i = j + 1;
  }
  return out;
}
function seaTree(root, grid) {                                       // every open tile's step towards the root, and its distance
  const N = COLS * ROWS, next = new Int32Array(N).fill(-1), d = new Int32Array(N).fill(-1), q = new Int32Array(N);
  const s = root[1] * COLS + root[0]; let qh = 0, qt = 0; q[qt++] = s; next[s] = s; d[s] = 0;
  while (qh < qt) {
    const cur = q[qh++], cc = cur % COLS, cr = (cur / COLS) | 0;
    for (const [dc, dr] of DIRS4) {
      const nc = cc + dc, nr = cr + dr, n = nr * COLS + nc;
      if (nc < 0 || nr < 0 || nc >= COLS || nr >= ROWS || d[n] >= 0 || !grid[n]) continue;
      next[n] = cur; d[n] = d[cur] + 1; q[qt++] = n;
    }
  }
  return { next, d };
}
function treePath(tree, from) { const out = []; for (let cur = from; cur !== tree.next[cur]; cur = tree.next[cur]) { const n = tree.next[cur]; out.push([n % COLS, (n / COLS) | 0]); } return out; }
function* bayMaker() {                                               // once a map: the water the boats may cross, the harbour, the course in, the berths, the moorings. In three steps (a redraw takes a frame for each); the boats sail the old bay until the new one is made
  if (!BOATS_ON || !PLAN || SHEET) { boats.length = 0; wakes.length = 0; bay = null; return; }
  const K = BK(), N = COLS * ROWS, shore = new Uint8Array(N).fill(255), BRIDGE = 11;
  // the work is cut wherever it has taken bay.frame_ms (studio QA recheck of C2, 2026-12-19: its first step held a
  // frame 89 to 197 ms in the first turns of a 1586 run); each cut is a frame of its own in the redraw
  const slice = K.frame_ms || 8; let tY = performance.now();
  const due = () => { if (performance.now() - tY < slice) return false; return true; };
  let q = [];
  for (let i = 0; i < N; i++) if (TG[i] !== T.WATER && TG[i] !== BRIDGE) { shore[i] = 0; q.push(i); }
  const D8 = DIRS4.concat([[1, 1], [1, -1], [-1, 1], [-1, -1]]);
  for (let d = 1; d <= 46 && q.length; d++) {                         // steps from the nearest land, by turns 4 and 8 ways (as the isometric page)
    const nx = [], dirs = d % 2 ? DIRS4 : D8;
    for (let k = 0; k < q.length; k++) {
      const i = q[k], c = i % COLS, r = (i / COLS) | 0;
      for (const [dc, dr] of dirs) { const cc = c + dc, rr = r + dr, n = rr * COLS + cc; if (cc < 0 || rr < 0 || cc >= COLS || rr >= ROWS || shore[n] !== 255) continue; shore[n] = d; nx.push(n); }
      if ((k & 4095) === 4095 && due()) { yield; tY = performance.now(); }
    }
    q = nx;
    if (due()) { yield; tY = performance.now(); }
  }
  yield; tY = performance.now();
  const sea = bayGrid(N), shipSea = bayGrid(N), occ = bayGrid(N), deep = K.ship_deep || 6;
  for (let i = 0; i < N; i++) { sea[i] = TG[i] === T.WATER && shore[i] >= (K.shore || 3) ? 1 : 0; shipSea[i] = sea[i] && shore[i] >= deep ? 1 : 0; }
  const block = (grid, c0, r0, c1, r1) => { for (let r = Math.max(0, r0); r <= Math.min(ROWS - 1, r1); r++) for (let c = Math.max(0, c0); c <= Math.min(COLS - 1, c1); c++) grid[r * COLS + c] = 0; };
  const mClear = K.clear_placed == null ? 2 : K.clear_placed, mShip = K.ship_clear_placed == null ? 3 : K.ship_clear_placed;
  if (due()) { yield; tY = performance.now(); }
  for (const p of MAP.placements || []) {                             // piers, moored ships: steer round them (a boat is drawn at its true length here, so a tile more than the isometric page keeps)
    const sp = SPR[p.sprite]; if (!sp || sp.kind === 'people') continue;
    const c0 = Math.floor(p.c), r0 = Math.floor(p.r), c1 = Math.ceil(p.c + (p.w || 1)) - 1, r1 = Math.ceil(p.r + (p.d || 1)) - 1;
    for (let r = Math.max(0, r0); r <= Math.min(ROWS - 1, r1); r++) for (let c = Math.max(0, c0); c <= Math.min(COLS - 1, c1); c++) occ[r * COLS + c] = 1;
    block(sea, c0 - mClear, r0 - mClear, c1 + mClear, r1 + mClear); block(shipSea, c0 - mShip, r0 - mShip, c1 + mShip, r1 + mShip);
  }
  for (let i = 0; i < N; i++) if (TG[i] === BRIDGE) { const c = i % COLS, r = (i / COLS) | 0; block(sea, c - 4, r - 4, c + 4, r + 4); block(shipSea, c - 6, r - 6, c + 6, r + 6); }
  if (due()) { yield; tY = performance.now(); }
  { const open = bayGrid(N), q2 = new Int32Array(N); let qh = 0, qt = 0;   // a ship's water is only what joins the open sea at the map's edge (a deep pool shut in by the piers is not)
    for (let i = 0; i < N; i++) { const c = i % COLS, r = (i / COLS) | 0; if (shipSea[i] && (c === 0 || r === 0 || c === COLS - 1 || r === ROWS - 1)) { open[i] = 1; q2[qt++] = i; } }
    while (qh < qt) { const cur = q2[qh++], cc = cur % COLS, cr = (cur / COLS) | 0; for (const [dc, dr] of DIRS4) { const nc = cc + dc, nr = cr + dr, n = nr * COLS + nc; if (nc < 0 || nr < 0 || nc >= COLS || nr >= ROWS || open[n] || !shipSea[n]) continue; open[n] = 1; q2[qt++] = n; } }
    shipSea.set(open); }
  yield; tY = performance.now();
  // the new bay is made on the side while the boats sail the old one, and put in only when done (studio QA second
  // recheck of C2, 2026-12-19: this last part held a frame 33 to 77 ms, and every boat and ship was thrown away)
  const lm = (MAP.landmarks || {}).dock;
  if (!lm) { boats.length = 0; wakes.length = 0; bay = null; return; }
  const dock = [Math.round(lm[0] * VS), Math.round(lm[1] * VS)];
  const nb = { shore, sea, shipSea, occ, harbour: null, berths: [], routes: [], avoid: bayGrid(N), moorings: [] };
  const anchorage = seaSearch(dock, null, shipSea, 60);              // the deep water nearest the docks that joins the open sea
  if (due()) { yield; tY = performance.now(); }
  if (anchorage) {                                                   // the course in: from the open sea's nearest edge of the map to the anchorage off the docks
    const t0 = seaTree(anchorage, shipSea);
    if (due()) { yield; tY = performance.now(); }
    let e = -1;
    for (let i = 0; i < N; i++) { const c = i % COLS, r = (i / COLS) | 0; if (t0.d[i] >= 0 && (c === 0 || r === 0 || c === COLS - 1 || r === ROWS - 1) && (e < 0 || t0.d[i] < t0.d[e])) e = i; }
    if (e >= 0) {
      const ec = e % COLS, er = (e / COLS) | 0, lead = K.lead_in || 25;
      const nrm = er === ROWS - 1 ? [0, 1] : er === 0 ? [0, -1] : ec === 0 ? [-1, 0] : [1, 0];
      nb.entry = [ec, er]; nb.nrm = nrm; nb.outside = [ec + nrm[0] * lead, er + nrm[1] * lead];
      const lane = [[ec, er]].concat(straighten([ec, er], treePath(t0, e), shipSea));
      nb.berths.push(anchorage); nb.routes.push(lane);
      const mark = (pts, R) => { for (let k = 1; k < pts.length; k++) { const a = pts[k - 1], b = pts[k], n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 2) + 1; for (let s = 0; s <= n; s++) { const x = Math.round(a[0] + (b[0] - a[0]) * s / n), y = Math.round(a[1] + (b[1] - a[1]) * s / n); for (let j = -R; j <= R; j++) for (let i2 = -R; i2 <= R; i2++) { const c = x + i2, r = y + j; if (c >= 0 && r >= 0 && c < COLS && r < ROWS) nb.avoid[r * COLS + c] = 1; } } } };
      mark(lane, K.lane_clear || 4);
      const sep = K.berth_apart || 8;                                // a second berth, off the course in, so a ship leaving does not sail through one moored
      // its course keeps off a ship lying at the first berth: the water round that berth is taken out, and the second berth
      // is chosen among what the open sea still reaches
      const g1 = shipSea.slice(), rr = Math.ceil(boatModel('galeon').L) + 1;
      for (let j = -rr; j <= rr; j++) for (let i2 = -rr; i2 <= rr; i2++) { const c = anchorage[0] + i2, r = anchorage[1] + j; if (c >= 0 && r >= 0 && c < COLS && r < ROWS && Math.hypot(i2, j) <= rr) g1[r * COLS + c] = 0; }
      const tE = g1[e] ? seaTree([ec, er], g1) : null;
      if (due()) { yield; tY = performance.now(); }
      let b1 = -1;
      for (let i = 0; tE && i < N; i++) {
        if (tE.d[i] < 0 || t0.d[i] < sep || t0.d[i] > 40 || (b1 >= 0 && t0.d[i] >= t0.d[b1])) continue;
        const c = i % COLS, r = (i / COLS) | 0;
        let far = true; for (let k = 1; k < lane.length && far; k++) { const a = lane[k - 1], b = lane[k], vx = b[0] - a[0], vy = b[1] - a[1], l2 = vx * vx + vy * vy || 1, u = Math.max(0, Math.min(1, ((c - a[0]) * vx + (r - a[1]) * vy) / l2)); if (Math.hypot(a[0] + vx * u - c, a[1] + vy * u - r) < sep) far = false; }
        if (far) b1 = i;
      }
      if (b1 >= 0) {
        const B1 = [b1 % COLS, (b1 / COLS) | 0], way = treePath(tE, b1).reverse().slice(1).concat([B1]);
        const route = [[ec, er]].concat(straighten([ec, er], way, g1));
        nb.berths.push(B1); nb.routes.push(route); mark(route.slice(-3), K.lane_clear || 4);
      }
      for (const B0 of nb.berths) mark([B0, B0], K.berth_clear || 6);
      for (const B0 of nb.berths) block(sea, B0[0] - 3, B0[1] - 3, B0[0] + 3, B0[1] + 3);   // a small boat never crosses a berth: a ship may lie there
    }
  }
  const harbour = nb.harbour = seaSearch(dock, null, sea, 14);      // the open water nearest the docks, for the small boats
  if (!harbour) { boats.length = 0; wakes.length = 0; bay = null; return; }
  if (due()) { yield; tY = performance.now(); }
  nb.homeTree = seaTree(harbour, sea);
  if (due()) { yield; tY = performance.now(); }
  const kinds = K.kinds || ['canoa', 'barca_pesca', 'bote', 'canoa'], clear = K.clear || 6, gap = K.gap || 3, spots = [];
  for (let j = -18; j <= 18; j++) for (let k = -18; k <= 18; k++) {   // one mooring each, just outside the pier basin, apart, off the course in
    const c = harbour[0] + k, r = harbour[1] + j, i = r * COLS + c;
    if (c >= 0 && r >= 0 && c < COLS && r < ROWS && sea[i] && !nb.avoid[i] && nb.homeTree.d[i] >= clear && nb.homeTree.d[i] <= clear + 10) spots.push([c, r]);
  }
  spots.sort((a, b) => hash(a[0] + ':' + a[1] + ':12') - hash(b[0] + ':' + b[1] + ':12'));
  for (const s of spots) if (nb.moorings.length < kinds.length && nb.moorings.every(m => Math.hypot(m[0] - s[0], m[1] - s[1]) >= gap + 1)) nb.moorings.push(s);
  const was = bay; bay = nb;
  // every boat and ship still on open water keeps her place and her course; one the new water does not hold goes, and
  // a small boat is made again only for a kind that has none left (studio QA second recheck of C2: the galleons went)
  const now = performance.now(), resting = boatsResting(), old = boats.splice(0), small = [];
  for (const b of old) {
    const ok = (x, y) => { const c = Math.round(x), r = Math.round(y); if (c < 0 || r < 0 || c >= COLS || r >= ROWS) return !!b.ship; const i = r * COLS + c; return b.ship ? !!(shipSea[i] || sea[i]) : !!sea[i]; };
    if (!ok(b.x, b.y)) continue;
    const moved = b.ship && was && b.berth != null && (!was.berths[b.berth] || String(was.berths[b.berth]) !== String(nb.berths[b.berth]));   // her berth moved: her course was for the old one (studio QA third recheck of C2)
    if (b.ship) { if (moved || b.berth == null || b.berth >= nb.berths.length || b.path.some(q => !ok(q[0], q[1]))) continue; b.route = nb.routes[b.berth]; boats.push(b); continue; }
    if (b.path.some(q => !ok(q[0], q[1])) || (b.to && !ok(b.to[0], b.to[1]))) { b.path = []; b.to = [b.x, b.y]; }
    small.push(b);
  }
  for (let k = 0; k < kinds.length; k++) {
    const home = nb.moorings[k] || null, mine = small.findIndex(b => b.kind === kinds[k]);
    if (mine >= 0) { const b = small.splice(mine, 1)[0]; b.home = home; boats.push(b); continue; }
    const at = resting && home ? home : seaNear(harbour, K.range || 26) || home;
    if (at) boats.push(newBoat(kinds[k], at, now, home));
  }
  window.__bay = { harbour, entry: nb.entry, berths: nb.berths, moorings: nb.moorings };
  makeBoatMeshes();
}
let bayKeyWas = null, bayWet = null;
function* bayKeyMaker() {                                            // what the bay is made from: the water and the bridges, and every placement in the water or near it; cut by time, its value the key (plan C3: 4 to 50 ms in the frame of the new city's first picture, made once a redraw and so never made fast)
  const slice = VOX.scale.redraw_ms || 10; let tY = performance.now();
  let h = 2166136261; const mix = v => { h ^= v; h = Math.imul(h, 16777619); };
  mix(COLS); mix(ROWS); mix(BOATS_ON ? 1 : 0);
  const W = COLS + 1, n = W * (ROWS + 1);                            // the water tiles summed from the top left, so a placement asks 'any water near?' in four reads (it searched each one's surroundings: 4 to 50 ms a redraw, in the frame of the new city's first picture; plan C3)
  if (!bayWet || bayWet.length !== n) bayWet = new Int32Array(n);
  const S = bayWet;
  for (let r = 0; r < ROWS; r++) {
    if (performance.now() - tY > slice) { yield; tY = performance.now(); }
    let run = 0; const o = r * COLS, a = r * W + 1, b = a + W;
    for (let c = 0; c < COLS; c++) { const t = TG[o + c]; mix(t === T.WATER ? 1 : t === 11 ? 2 : 0); if (t === T.WATER) run++; S[b + c] = S[a + c] + run; }
  }
  const K = BK(), R = Math.max(K.clear_placed == null ? 2 : K.clear_placed, K.ship_clear_placed == null ? 3 : K.ship_clear_placed) + 1;
  for (const p of MAP.placements || []) {
    const sp = SPR[p.sprite]; if (!sp || sp.kind === 'people') continue;
    const r0 = Math.max(0, Math.floor(p.r) - R), r1 = Math.min(ROWS - 1, Math.ceil(p.r + (p.d || 1)) + R);
    const c0 = Math.max(0, Math.floor(p.c) - R), c1 = Math.min(COLS - 1, Math.ceil(p.c + (p.w || 1)) + R);
    const wet = r0 <= r1 && c0 <= c1 && S[(r1 + 1) * W + c1 + 1] - S[r0 * W + c1 + 1] - S[(r1 + 1) * W + c0] + S[r0 * W + c0] > 0;
    if (wet) { mix(hash(p.sprite)); mix(Math.round(p.c * 8)); mix(Math.round(p.r * 8)); mix(Math.round((p.w || 1) * 8)); mix(Math.round((p.d || 1) * 8)); }
  }
  const lm = (MAP.landmarks || {}).dock; if (lm) { mix(Math.round(lm[0] * 8)); mix(Math.round(lm[1] * 8)); }
  return h >>> 0;
}
function bayOcc(occ) {                                                // the tiles under a placement (read by the boats' check)
  occ.fill(0);
  for (const p of MAP.placements || []) {
    const sp = SPR[p.sprite]; if (!sp || sp.kind === 'people') continue;
    const c0 = Math.floor(p.c), r0 = Math.floor(p.r), c1 = Math.ceil(p.c + (p.w || 1)) - 1, r1 = Math.ceil(p.r + (p.d || 1)) - 1;
    for (let r = Math.max(0, r0); r <= Math.min(ROWS - 1, r1); r++) for (let c = Math.max(0, c0); c <= Math.min(COLS - 1, c1); c++) occ[r * COLS + c] = 1;
  }
}
function boatsResting() {                                           // dusk to dawn, or a squall (a forced hour or rain counts from the first frame, so a still picture of the night shows them moored)
  const K = BK(), p = DAY_FORCED != null ? +DAY_FORCED || 0 : DAYP, rain = RAIN_FORCED != null ? +RAIN_FORCED || 0 : RAIN;
  return p > (K.home_at || 0.76) || p < (K.out_at || 0.08) || rain > (K.rain_home || 0.35);
}
function seaNear(p, R, self) {                                       // a random open-water tile within R of p, reachable, off the docks, off the course in and clear of other boats
  const K = BK(), clear = K.clear || 6, gap = K.gap || 3;
  for (let k = 0; k < 60; k++) {
    const c = p[0] + Math.round((boatRand() * 2 - 1) * R), r = p[1] + Math.round((boatRand() * 2 - 1) * R), i = r * COLS + c;
    if (c < 0 || r < 0 || c >= COLS || r >= ROWS || !bay.sea[i] || bay.avoid[i] || bay.homeTree.d[i] < clear) continue;
    if (boats.some(b => b !== self && [b.to || [b.x, b.y], [b.x, b.y], b.home].some(q => q && Math.hypot(q[0] - c, q[1] - r) < gap * 2))) continue;   // clear of where each other boat is, is going and lies at night
    return [c, r];
  }
  if (window.__boats) window.__boats.nowhere = (window.__boats.nowhere || 0) + 1;   // no open water found this time (the check counts it)
  return null;
}
function newBoat(kind, at, now, home) {
  const K = BK(), M = boatModel(kind, true);
  return { kind, M, x: at[0], y: at[1], path: [], speed: M.ship ? (K.ship_speed || 3.2) : (K.speed || 1.1), wait: now + boatRand() * ((K.wait || [4, 14])[1] * 1000),
           hd: boatRand() * Math.PI * 2, bob: boatRand() * 6.28, emit: 0, ship: M.ship, home: home || null, to: at, mx: 0, my: 0 };
}
function shipComes(home, now, docked) {                              // a fleet home this turn: a ship sails in from the open sea to a free berth
  if (!bay || !bay.berths.length) return;
  const ships = boats.filter(b => b.ship), K = BK();
  if (ships.length >= Math.min(K.ship_max || 2, bay.berths.length) || ships.some(b => b.leaving)) return;   // the bay is full, or one is on her way out along the same course
  const k = bay.berths.findIndex((B0, i) => !ships.some(b => b.berth === i));
  if (k < 0) return;
  const back = ships.filter(o => o.path.length).length * 10, from = [bay.outside[0] + bay.nrm[0] * back, bay.outside[1] + bay.nrm[1] * back];   // one already coming in: this one starts further out, behind her
  const route = bay.routes[k], b = newBoat(home >= 4 ? 'galeon' : 'patache', docked ? bay.berths[k] : from, now);
  b.berth = k; b.route = route; b.wait = 0; b.salute = !docked;       // she owes the harbour a salute as she comes in (A6)
  if (docked) { const a = route[route.length - 2] || bay.outside, z = route[route.length - 1]; b.hd = Math.atan2(z[1] - a[1], z[0] - a[0]); b.moored = now; }
  else { b.path = route.map(p => p.slice()); b.hd = Math.atan2(route[0][1] - b.y, route[0][0] - b.x); }
  boats.push(b);
  return b;
}
function makeBoatMeshes() {
  const kinds = (BK().kinds || ['canoa', 'barca_pesca', 'bote', 'canoa']), cap = kinds.reduce((a, k) => a + boatModel(k, true).boxes.length, 0) + 2 * boatModel('galeon').boxes.length + 24;
  const geo = new THREE.BoxGeometry(1, 1, 1);
  if (!boatMesh || boatMesh.instanceMatrix.count < cap) {
    if (boatMesh) { scene.remove(boatMesh); boatMesh.material.dispose(); }
    boatMesh = new THREE.InstancedMesh(geo, clouded(new THREE.MeshLambertMaterial({ vertexColors: false })), cap);
    boatMesh.frustumCulled = false; boatMesh.receiveShadow = true; boatMesh.count = 0; scene.add(boatMesh);
  }
  const N = (VOX.weather || {}).night || {}, WK = BK().wake || {};
  if (!wakeMesh) {
    wakeMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.01, 1), new THREE.MeshBasicMaterial({ color: '#ffffff', transparent: true, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), WK.max || 700);
    wakeMesh.frustumCulled = false; wakeMesh.count = 0; scene.add(wakeMesh);
    boatLampMesh = new THREE.InstancedMesh(geo, new THREE.MeshBasicMaterial({ color: N.lamp || '#ffc46e', transparent: true, opacity: 0, fog: false }), 12);
    boatLampMesh.frustumCulled = false; boatLampMesh.count = 0; scene.add(boatLampMesh);
    boatPoolMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.01, 1), new THREE.MeshBasicMaterial({ color: N.lamp || '#ffc46e', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false }), 24);
    boatPoolMesh.frustumCulled = false; boatPoolMesh.count = 0; scene.add(boatPoolMesh);
  }
}
function updateBoats(dt, now) {
  if (!bay || !boatMesh) return;
  const K = BK(), still = !!SHOT, resting = boatsResting(), gap = K.gap || 3, W0 = K.wait || [4, 14];
  if (!still) for (let i = boats.length - 1; i >= 0; i--) {
    const b = boats[i];
    if (!b.ship && b.home && !(b.dodging > now)) {                  // dusk or a squall: back to the mooring (again, if held up); morning: out again, one by one
      const home = b.to === b.home;
      if (resting && (!home || (!b.path.length && Math.hypot(b.x - b.home[0], b.y - b.home[1]) > 0.5))) {
        const from = [Math.round(b.x), Math.round(b.y)];
        b.path = straighten(from, seaSearch(from, b.home, bay.sea) || [], bay.sea); b.to = b.home; b.wait = now;
      } else if (!resting && home && !b.path.length && !b.out) { b.out = true; b.wait = now + boatRand() * W0[1] * 1000; }
      if (!resting && !home) b.out = false;
      if (resting) b.out = false;
    }
    if (b.ship) {
      if (!b.path.length && !b.leaving) {                            // at her berth a while; then out the way she came, unless another is coming in
        if (!b.moored) b.moored = now;
        if (now - b.moored > (K.ship_stay_s || 60) * 1000 && !boats.some(o => o.ship && o !== b && o.path.length && !o.leaving)) { b.leaving = true; b.path = b.route.slice(0, -1).reverse().concat([bay.outside]).map(p => p.slice()); }
      } else if (!b.path.length && b.leaving) { boats.splice(i, 1); continue; }
    } else if (!b.path.length && now >= b.wait && !(resting && b.home)) {
      const to = seaNear(bay.harbour, K.range || 26, b);
      if (to) { const from = [Math.round(b.x), Math.round(b.y)]; b.path = straighten(from, seaSearch(from, to, bay.sea) || [], bay.sea); if (b.path.length) b.to = to; }
      b.wait = now + (W0[0] + boatRand() * (W0[1] - W0[0])) * 1000;
    }
    let mx = 0, my = 0;
    if (b.path.length) {
      const [tx, ty] = b.path[0], dir = Math.atan2(ty - b.y, tx - b.x), turn = (b.ship ? (K.ship_turn || 0.5) : (K.turn || 2)) * dt;
      const d0 = Math.atan2(Math.sin(dir - b.hd), Math.cos(dir - b.hd)), hd = b.hd + Math.max(-turn, Math.min(turn, d0)), df = Math.atan2(Math.sin(dir - hd), Math.cos(dir - hd));
      let go = Math.abs(df) > 0.9 ? 0 : Math.cos(df);                // she turns before she goes: always bow first
      const ux = Math.cos(hd), uy = Math.sin(hd), me = boats.indexOf(b);
      let hold = false;
      for (let k = 0; k < boats.length && !hold; k++) {              // something close ahead: hold until it has passed (the earlier in the list has the way; a ship has it over a boat; one lying still is always gone round)
        const o = boats[k]; if (o === b) continue;
        const dx = o.x - b.x, dy = o.y - b.y, ahead = dx * ux + dy * uy, side = Math.abs(dx * uy - dy * ux);
        if (b.ship) { if (ahead > 0 && ahead < b.M.L / 2 + o.M.L / 2 + 0.8 && side < b.M.W / 2 + o.M.L / 2 + 0.5) { hold = true; if (!o.ship && !o.path.length && !(o.dodging > now)) o.nudged = now; } }   // a boat lying in her way is asked to move off
        else if ((o.ship || k < me || !o.path.length) && Math.hypot(dx, dy) < (o.ship ? gap * 2 + o.M.L / 2 : gap) && (dx * (tx - b.x) + dy * (ty - b.y)) > 0) hold = true;
      }
      let budget = hold ? 0 : b.speed * dt * go * (b.ship ? 1 : 1 + 0.3 * WIND), nx = b.x, ny = b.y, reached = false;
      if (budget > 0) { const dx = tx - nx, dy = ty - ny, d = Math.hypot(dx, dy); if (d <= budget) { nx = tx; ny = ty; reached = true; } else { nx += dx / d * budget; ny += dy / d * budget; } }   // at a turn of the course she stops for the frame, to turn her bow to the next leg
      // Last, the hulls themselves: she takes the step (and the turn) only if her hull, a little larger, then meets no other boat's;
      // a step that only draws two already touching apart is let through. Else she turns alone if that is clear, or waits.
      const PAD = K.hull_pad == null ? 0.15 : K.hull_pad, clearAt = (x, y, h) => boats.every(o => o === b || !hullsMeet(hullBox(b, x, y, h, PAD), hullBox(o, o.x, o.y, o.hd, 0)) || (hullsMeet(hullBox(b, b.x, b.y, b.hd, PAD), hullBox(o, o.x, o.y, o.hd, 0)) && Math.hypot(o.x - x, o.y - y) > Math.hypot(o.x - b.x, o.y - b.y)));
      if (clearAt(nx, ny, hd)) { mx = nx - b.x; my = ny - b.y; b.x = nx; b.y = ny; b.hd = hd; if (reached) b.path.shift(); }
      else { hold = true; if (clearAt(b.x, b.y, hd)) b.hd = hd; }
      if (hold) { b.held = (b.held || 0) + dt; if (!b.ship && b.held > 3) { b.held = 0; b.path = []; b.wait = now; } if (b.ship && b.held > 8) for (const o of boats) if (!o.ship && !o.path.length && !(o.dodging > now) && Math.hypot(o.x - b.x, o.y - b.y) < b.M.L + 2) o.nudged = now; } else b.held = 0;   // a ship held long asks the boats lying near her to move off
    }
    if (!b.ship && b.nudged && !b.path.length && now - b.nudged < 500) {   // a ship needs the water this boat lies on: it moves off a little, even at night
      const to = seaNear([Math.round(b.x), Math.round(b.y)], 15, b);
      if (to) { const from = [Math.round(b.x), Math.round(b.y)]; b.path = straighten(from, seaSearch(from, to, bay.sea) || [], bay.sea); b.to = to; b.dodging = now + 15000; b.wait = now + 15000; }
      b.nudged = 0;
    }
    b.mx = mx; b.my = my;
    if (mx || my) {                                                  // the wake: two arms off the stern, spreading, and a line down the middle
      const WK = K.wake || {}, every = b.ship ? (WK.every_ship || 0.4) : (WK.every || 0.16), ux = Math.cos(b.hd), uy = Math.sin(b.hd), sx = b.x + 0.5 - ux * b.M.L * 0.48, sy = b.y + 0.5 - uy * b.M.L * 0.48, v = b.ship ? (WK.spread_ship || 0.5) : (WK.spread || 0.3);
      b.emit += Math.hypot(mx, my);                                  // a piece every so many tiles sailed, so a fast ship does not lay them on top of each other
      while (b.emit > every && wakes.length < (WK.max || 700)) {
        b.emit -= every;
        const life = b.ship ? (WK.life_ship || 2.2) : (WK.life || 1.8);
        const f = b.ship ? 1 : (WK.small == null ? 0.5 : WK.small);   // a small boat's wake is fainter than a ship's
        for (const sd of [-1, 1]) wakes.push({ x: sx, z: sy, vx: -uy * sd * v - ux * 0.1, vz: ux * sd * v - uy * 0.1, k: 0, life, s: b.ship ? 1.5 : 1, f });
        wakes.push({ x: sx, z: sy, vx: -ux * 0.06, vz: -uy * 0.06, k: 0, life: life * 0.6, s: b.ship ? 1.2 : 0.8, f });
      }
      if (b.emit > every) b.emit = 0;
    }
  }
  drawBoats(dt, now, still);
  if (now - boatCheckAt > 250) { boatCheckAt = now; checkBoats(); }
}
function boatPose(b, now, still) {                                   // where she is and how she lies: on the water, turned to her heading, riding the swell
  const Mv = (VOX.weather || {}).movers || {}, bob = still ? 0 : (Mv.bob == null ? 0.05 : Mv.bob) * (b.ship ? 0.8 : 1), roll = still ? 0 : Math.sin(now / 1100 + b.bob) * (0.03 + 0.04 * WIND) * (b.ship ? 0.5 : 1), pitch = still ? 0 : Math.sin(now / 700 + b.bob * 2) * 0.02;
  bE.set(roll, -b.hd, pitch, 'YXZ'); bq.setFromEuler(bE);
  return [b.x + 0.5, -B + Math.sin(now / 900 + b.bob) * bob, b.y + 0.5];
}
function drawBoats(dt, now, still) {
  const N = (VOX.weather || {}).night || {}, WK = BK().wake || {};
  let n = 0, l = 0;
  for (const b of boats) {
    const [px, py, pz] = boatPose(b, now, still);
    for (const bx of b.M.boxes) {
      bV.set((bx[0] + bx[3]) / 2, (bx[1] + bx[4]) / 2, (bx[2] + bx[5]) / 2).applyQuaternion(bq);
      vP.set(px + bV.x, py + bV.y, pz + bV.z); vS.set(bx[3] - bx[0], bx[4] - bx[1], bx[5] - bx[2]);
      boatMesh.setMatrixAt(n, m4.compose(vP, bq, vS));
      boatCol.set(bx[6]); if (bx[7]) boatCol.offsetHSL(0, 0, bx[7]); boatMesh.setColorAt(n, boatCol); n++;
    }
    if (NIGHT > 0.02 && l < 12) {                                    // a lantern at her stern, and its light on the water
      bV.set(...b.M.lamp).applyQuaternion(bq); const BL = BK().lantern || {}, s = b.ship ? 0.12 : 0.08, r = b.ship ? (BL.pool_ship || 1) : (BL.pool || 0.7);
      vP.set(px + bV.x, py + bV.y, pz + bV.z); vS.set(s, s, s); boatLampMesh.setMatrixAt(l, m4.compose(vP, q0, vS));
      for (let k = 0; k < 2; k++) { vP.set(px + bV.x, -B + 0.015 + k * 0.004, pz + bV.z); vS.set(r * (k ? 0.5 : 1), 1, r * (k ? 0.5 : 1)); boatPoolMesh.setMatrixAt(l * 2 + k, m4.compose(vP, q0, vS)); }
      l++;
    }
  }
  boatMesh.count = n; boatMesh.instanceMatrix.needsUpdate = true; if (boatMesh.instanceColor) boatMesh.instanceColor.needsUpdate = true;
  boatLampMesh.count = l; boatPoolMesh.count = l * 2; boatLampMesh.instanceMatrix.needsUpdate = boatPoolMesh.instanceMatrix.needsUpdate = true;
  boatLampMesh.visible = boatPoolMesh.visible = l > 0;
  if (l) { boatLampMesh.material.opacity = Math.min(1, NIGHT * 1.6) * (0.93 + 0.07 * Math.sin(now / 90) * Math.sin(now / 37)); boatPoolMesh.material.opacity = ((BK().lantern || {}).glow == null ? 0.1 : BK().lantern.glow) * NIGHT; }
  const foam = boatCol.set(WK.color || '#eef6f4'), strength = (WK.strength == null ? 0.22 : WK.strength) * (1 - 0.85 * NIGHT), y = -B + 0.013;
  let w = 0;
  for (let i = wakes.length - 1; i >= 0; i--) {                      // a wake's piece grows, drifts out and fades
    const p = wakes[i]; if (!still) p.k += dt / p.life;
    if (p.k >= 1) { wakes[i] = wakes[wakes.length - 1]; wakes.pop(); continue; }
    if (!still) { p.x += p.vx * dt; p.z += p.vz * dt; p.vx *= 1 - dt * 0.6; p.vz *= 1 - dt * 0.6; }
    const s = p.s * (0.1 + 0.35 * p.k);
    vP.set(p.x, y, p.z); vS.set(s, 1, s); wakeMesh.setMatrixAt(w, m4.compose(vP, q0, vS));
    fxCol.copy(foam).multiplyScalar(strength * p.f * (1 - p.k)); wakeMesh.setColorAt(w, fxCol); w++;
  }
  wakeMesh.count = w; wakeMesh.instanceMatrix.needsUpdate = true; if (wakeMesh.instanceColor) wakeMesh.instanceColor.needsUpdate = true;
}
/* The check (A5's "done when"): four times a second, every boat's hull is tried against the land, the bridges, the
   placed things (piers, moored ships) and the other boats, and every boat under way against her own heading. The
   counts are in window.__boats and the body's data-boats, for tools that watch the page; they change nothing. */
function hullBox(b, x, y, hd, pad) { return { cx: x + 0.5, cy: y + 0.5, ux: Math.cos(hd), uy: Math.sin(hd), h: b.M.L * 0.46 + pad, w: b.M.W / 2 + pad }; }   // a hull's outline on the water, seen from above
function hullsMeet(r, o) {                                           // two hulls overlap: no axis of either separates them
  const dx = o.cx - r.cx, dy = o.cy - r.cy, pr = (t, ax, ay) => t.h * Math.abs(t.ux * ax + t.uy * ay) + t.w * Math.abs(-t.uy * ax + t.ux * ay);
  return ![[r.ux, r.uy], [-r.uy, r.ux], [o.ux, o.uy], [-o.uy, o.ux]].some(([ax, ay]) => Math.abs(dx * ax + dy * ay) > pr(r, ax, ay) + pr(o, ax, ay));
}
function checkBoats() {
  const C = window.__boats || (window.__boats = { checks: 0, land: 0, placed: 0, touch: 0, astern: 0, under_way: 0, seen: [] });
  C.checks++;
  const R = boats.map(b => hullBox(b, b.x, b.y, b.hd, 0)), note = (what, b) => { if (C.seen.length < 12) C.seen.push([what, b.kind, +b.x.toFixed(1), +b.y.toFixed(1), Math.round(performance.now())]); };
  boats.forEach((b, i) => {
    const r = R[i]; let land = false, placed = false;
    for (const [a, s] of [[1, 0], [-1, 0], [0, 1], [0, -1], [0.8, 1], [0.8, -1], [-0.8, 1], [-0.8, -1]]) {
      const x = r.cx + r.ux * r.h * a - r.uy * r.w * s, y = r.cy + r.uy * r.h * a + r.ux * r.w * s, c = Math.floor(x), q = Math.floor(y);
      if (c < 0 || q < 0 || c >= COLS || q >= ROWS) continue;          // beyond the map is open sea
      if (TG[q * COLS + c] !== T.WATER) land = true;
      if (bay.occ[q * COLS + c]) placed = true;
    }
    if (land) { C.land++; note('land', b); }
    if (placed) { C.placed++; note('placed', b); }
    if (b.mx || b.my) { C.under_way++; const l = Math.hypot(b.mx, b.my); if ((b.mx * r.ux + b.my * r.uy) / l < 0.5) { C.astern++; note('astern', b); } }
    for (let j = i + 1; j < boats.length; j++) if (hullsMeet(r, R[j])) { C.touch++; note('touch ' + boats[j].kind, b); }
  });
  const ships = boats.filter(b => b.ship);
  C.ships = ships.length; C.small = boats.length - ships.length; C.moored = boats.filter(b => !b.ship && b.home && !b.path.length && Math.hypot(b.x - b.home[0], b.y - b.home[1]) < 0.6).length;
  C.ship_at = ships.map(b => [b.kind, +b.x.toFixed(1), +b.y.toFixed(1), b.leaving ? 'out' : b.path.length ? 'in' : 'berth']);
  document.body.dataset.boats = `small ${C.small} moored ${C.moored} ships ${C.ships} land ${C.land} placed ${C.placed} touch ${C.touch} astern ${C.astern}`;
}

let NIGHT = 0, DAYP = 0.4, lampsDirty = true, lampMesh = null, poolMesh = null;
function nightAt(p) {
  const N = (VOX.weather || {}).night || {}, dawn = N.dawn || 0.08, fall = N.fall || 0.80, full = N.full || 0.90;
  return p < dawn ? 1 - p / dawn : p < fall ? 0 : Math.min(1, (p - fall) / (full - fall));
}
function updateNight(now) {
  const N = (VOX.weather || {}).night || {};
  NIGHT = nightAt(DAYP);
  if (lampsDirty && !(placing && lampMesh)) {                        // not from a half-made list (the old lamps stay lit a few frames)
    const lm = lampMesh ? lampMesh.material : new THREE.MeshBasicMaterial({ color: N.lamp || '#ffc46e', transparent: true, opacity: 0, fog: false });   // the materials stay from one redraw to the next: no program to compile again
    if (lampMesh) { scene.remove(lampMesh); lampMesh.geometry.dispose(); }
    lampMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 1, 1), lm, Math.max(1, lamps.length));
    lampMesh.frustumCulled = false; scene.add(lampMesh);
    lamps.forEach((L, i) => { vP.set((L[0] + L[3]) / 2, (L[1] + L[4]) / 2, (L[2] + L[5]) / 2); vS.set(L[3] - L[0], L[4] - L[1], L[5] - L[2]); lampMesh.setMatrixAt(i, m4.compose(vP, q0, vS)); });
    lampMesh.count = lamps.length; lampMesh.instanceMatrix.needsUpdate = true; lampsDirty = false;
    // the pool of light each one throws on the ground before it: two warm squares, a small bright one in a wide faint one
    const pm = poolMesh ? poolMesh.material : new THREE.MeshBasicMaterial({ color: N.lamp || '#ffc46e', transparent: true, opacity: 0, depthWrite: false, blending: THREE.AdditiveBlending, fog: false });
    if (poolMesh) { scene.remove(poolMesh); poolMesh.geometry.dispose(); }
    poolMesh = new THREE.InstancedMesh(new THREE.BoxGeometry(1, 0.01, 1), pm, Math.max(1, lamps.length * 2));
    poolMesh.frustumCulled = false; scene.add(poolMesh);
    lamps.forEach((L, i) => {
      const torch = L[7], fc = L[8], cx = fc === 'x0' ? L[0] - 0.55 : fc === 'x1' ? L[3] + 0.55 : (L[0] + L[3]) / 2, cz = torch || fc === 'x0' || fc === 'x1' ? (L[2] + L[5]) / 2 : fc === 'z0' ? L[2] - 0.55 : L[5] + 0.55, r = (torch ? N.pool_lantern : N.pool_window) || (torch ? 2.2 : 1.1);
      for (let k = 0; k < 2; k++) { vP.set(cx, 0.02 + k * 0.004, cz); vS.set(r * (k ? 0.5 : 1), 1, r * (k ? 0.5 : 1)); poolMesh.setMatrixAt(i * 2 + k, m4.compose(vP, q0, vS)); }
    });
    poolMesh.count = lamps.length * 2; poolMesh.instanceMatrix.needsUpdate = true;
  }
  lampMesh.visible = poolMesh.visible = NIGHT > 0.02 && lamps.length > 0;
  if (poolMesh.visible) poolMesh.material.opacity = (N.pool == null ? 0.16 : N.pool) * NIGHT;
  if (lampMesh.visible) lampMesh.material.opacity = Math.min(1, NIGHT * 1.6) * (0.93 + 0.07 * Math.sin(now / 90) * Math.sin(now / 37));   // the lights come on at dusk, before it is dark; they waver a little
}
function say(a, html) {                                              // a line over someone's head, for bubble_s seconds; the follow camera turns to whoever spoke last
  if (!a.bubble) { a.bubble = document.createElement('div'); a.bubble.className = 'bubble'; $('labels').appendChild(a.bubble); }
  a.bubble.classList.add('hide');                                    // shown by the labels' layout at the next frame, not at the corner of the picture
  a.bubble.innerHTML = html; a.bubble._sz = null; a.saidAt = performance.now(); a.bubbleWait = 0;   // a new line: measured again, and it queues as the newest
  a.bubbleUntil = SHOT === 'follow' ? Infinity : performance.now() + ((VOX.camera || {}).bubble_s || 9) * 1000;   // a still picture of the follow view keeps the last line up
  speaker = a; speakerAt = performance.now();
}
/* The notables (docs/view/VISTA_PLAN.md, A2; the isometric page's): named people of the view, not of the simulation, from
   the map's world file (MAP.notables). Each keeps a day of her own, stop after stop with a dwell at each, round and
   round; her pupils keep close in town and wait at the school when she goes home; and now and then, standing
   still, she says one of the lines of the stop she is at (else one of her own). A line takes notice of the hour:
   none is begun after dusk, and one still up when night falls is taken down, so no daytime line is heard at night
   (the isometric page had María Mulata's "el sol aprieta" at night). Their colours are their own kind's where the
   look data has one, else their stand-in's, as on the isometric page: their own look waits on the people's art. */
const notables = [];
function spawnNotables() {
  const P = VOX.people || {}, kindOf = n => P[n.sprite] ? n.sprite : (n.stand_in || 'vecino');
  for (const n of MAP.notables || []) {
    if (actors.has(n.name)) continue;
    const home = snapWalk((n.home || [0, 0]).map(v => Math.round(v)));
    const a = makeActor(n.name, kindOf(n), home, true, n.sprite);
    a.notable = n; a.leg = -1; a.nextLine = performance.now() + 20000 + rand() * 30000;
    a.followers = (n.followers || []).map((f, i) => {
      const b = makeActor(f.name || (n.name + ' ' + i), kindOf(f), snapWalk((f.home || n.home).map(v => Math.round(v))), true, f.sprite);
      b.leader = a; b.base = snapWalk((f.home || n.home).map(v => Math.round(v))); b.lag = 1.2 + i * 1.1; b.side = i;
      if (f.scale && f.scale !== 1) b.g.scale.setScalar(f.scale);
      return b;
    });
    notables.push(a);
  }
}
const DUSK = 0.78;                                                   // a line is down by here: night falls from 0.80 (weather.night.fall)
function dayHour() { return DAYP > 0.08 && DAYP < DUSK; }
let SUNSET = 0, WET = 0;
const sunsetCol = new THREE.Color();
function updateSun(dt) {                                             // each frame: how far into the evening (SUNSET), the sun's step, and how wet the town is (WET)
  const SS = (VOX.light || {}).sunset || {}, Wt = (VOX.weather || {}).wet || {};
  const soak = Math.min(1, RAIN / (Wt.full || 0.5));                 // a squall half as hard as the hardest soaks the town (studio QA of B7, finding 5: the town was never wetter than the rain, so it was never seen drying)
  WET = SHOT || RAIN_FORCED != null ? soak : soak > WET ? WET + (soak - WET) * Math.min(1, dt / (Wt.wet_s == null ? 2 : Wt.wet_s)) : Math.max(soak, WET - dt / (Wt.dry_s == null ? 8 : Wt.dry_s));   // wet as the squall comes, dry slowly after it
  wetU.uWet.value = WET;
  if (SS.off) { SUNSET = 0; return; }
  const from = SS.from == null ? 0.6 : SS.from, to = SS.to == null ? DUSK : SS.to, u = Math.max(0, Math.min(1, (DAYP - from) / (to - from)));
  SUNSET = u * u * (3 - 2 * u);
  const steps = SS.steps == null ? 6 : SS.steps, st = Math.round(SUNSET * steps);
  if (st !== sunStep) { sunStep = st; placeSun(st / steps); }       // the shadow is drawn again only at a step: a few times an evening, not every frame
}
/* A line's hour (studio QA of A2, 2026-12-17: the rule knew day from night and nothing more, so "Buenas tardes"
   could be said only in the morning). A line in the world file is a string, for any hour of daylight, or
   {say, hour}: it may start only inside its hour's window (voxels.json, notables.hours) and is down by the
   window's end. Half the line, but never more than 55% of its window, must fit: with the whole daylight as the
   window this is the rule as it was. */
function lineOf(l) {
  const H = ((VOX.notables || {}).hours || {})[typeof l === 'string' ? '' : l.hour] || [0.08, DUSK];
  return { say: typeof l === 'string' ? l : l.say, from: H[0], to: Math.min(DUSK, H[1]) };
}
function lineRoom(L) {                                               // how long a line begun now may stay up, in ms; below 0 it may not begin
  if (DAYP < L.from || DAYP >= L.to) return -1;
  return DAY_FORCED != null ? Infinity : (L.to - DAYP) * SPEED * 1000;   // a forced hour never comes to the window's end
}
function lineUntil(a, now, until) {                                  // the follow camera keeps a line up for its time from when the eye arrives: a notable's only while it is up, by day, and in its window
  if (!a.notable) return until;
  if (!(now < a.bubbleUntil) || !dayHour() || a.bubbleUntil === Infinity) return a.bubbleUntil;
  return DAY_FORCED != null ? until : Math.min(until, now + ((a.lineTo == null ? DUSK : a.lineTo) - DAYP) * SPEED * 1000);
}
function updateNotables(now) {
  for (const a of notables) {
    const n = a.notable, day = n.day || [];
    a.house = true;                                                  // never one of the wandering crowd
    if (!a.path.length && !a.plan.length && now >= a.wait && day.length) {   // on to the next stop of her day
      a.leg = (a.leg + 1) % day.length;
      const st = day[a.leg];
      a.plan.push({ to: snapWalk(st.at.map(v => Math.round(v))), dwell: (st.dwell || 20) * 1000 * (0.8 + rand() * 0.4) });
      a.speed = (st.speed || 3.2) * 0.7; a.inTown = !!st.town;
    }
    const still = !a.path.length && !a.plan.length;
    if (a.bubble && now < a.bubbleUntil && a.bubbleUntil !== Infinity && !dayHour()) a.bubbleUntil = now;   // night has fallen: a daytime line is not left hanging
    if (now >= a.nextLine) {                                         // she speaks standing still, by day, a line whose hour it is, and only when at least half of it fits in its hour
      const st = day[Math.max(0, a.leg)] || {}, pool = (st.lines && st.lines.length ? st.lines : n.lines) || [], half = ((VOX.camera || {}).bubble_s || 9) * 500;
      const fit = still && dayHour() ? pool.map(lineOf).filter(L => lineRoom(L) >= Math.min(half, (L.to - L.from) * SPEED * 1000 * 0.55)) : [];   // never more than 55% of the window: below 6.5 s a turn nobody spoke at all (studio QA, 2026-12-17)
      if (!fit.length) a.nextLine = now + ((VOX.notables || {}).retry_s || 0.25) * 1000;   // look again soon: at the stream's pace a window to begin in is a second or two
      else {
        const L = fit[(rand() * fit.length) | 0];
        say(a, '<b>' + esc(a.name) + '</b>«' + esc(L.say) + '»');
        a.mood = (VOX.notables || {}).mood || 'contento'; a.moodUntil = now + moodMs();   // a happy word: its mark is shown only while the line is up
        a.bubbleUntil = Math.min(a.bubbleUntil, now + lineRoom(L)); a.lineTo = L.to;   // down by the end of its hour (dusk for a line of any hour)
        a.nextLine = now + (n.every || 75) * 1000 * (0.7 + rand() * 0.6);
      }
    }
    for (const b of a.followers) {                                   // her pupils keep close in town, and wait at the school when she goes home
      b.house = true;
      if (b.path.length || now < b.wait) continue;
      const goal = a.inTown ? (a.path.length ? [a.x - b.lag, a.z - b.lag * 0.4] : [a.x + (b.side ? 0.4 : 1.6), a.z + (b.side ? 1.6 : 0.4)]) : null;
      if (goal) { const g = snapWalk(goal.map(v => Math.floor(v))); if (Math.abs(b.x - g[0] - 0.5) + Math.abs(b.z - g[1] - 0.5) > 0.9) { b.path = findPath([Math.floor(b.x), Math.floor(b.z)], g, b.salt); b.speed = Math.max(2.2, a.speed * 1.1); } b.wait = now + 400; }
      else if (Math.abs(b.x - b.base[0]) + Math.abs(b.z - b.base[1]) > 3) { b.path = findPath([Math.floor(b.x), Math.floor(b.z)], b.base, b.salt); b.speed = 2.2; b.wait = now + 4000; }
      else { const q = snapWalk([b.base[0] + ((rand() * 7) | 0) - 3, b.base[1] + ((rand() * 7) | 0) - 3]); b.path = findPath([Math.floor(b.x), Math.floor(b.z)], q, b.salt); b.speed = 1.6; b.wait = now + 5000 + rand() * 6000; }
    }
  }
}
function takeThoughts(list) {
  const latest = Math.max(0, ...(list || []).map(t => t.turn || 0));
  for (const t of list || []) {
    if (t.id <= lastThoughtId) continue;
    lastThoughtId = t.id;
    addCard(t);
    const a = actors.get(t.name);
    if (!a || !t.voice || (t.turn || 0) < latest) continue;        // only the latest turn's lines: the server keeps old ones, and a page just opened must not show them all at once
    say(a, '<b>' + esc(t.name) + '</b>«' + esc(t.voice) + '»');
    a.mood = t.mood; a.moodUntil = performance.now() + moodMs();      // the mood mark over the head (the isometric page's MOOD_MARK)
  }
}
const moodMs = () => (((VOX.camera || {}).mood_s) || 14) * 1000;

function moveActor(a, dt, now, t) {
  if (!a.path.length && now >= a.wait) {
    if (a.plan.length) {
      const next = a.plan.shift();
      a.path = findPath([Math.floor(a.x), Math.floor(a.z)], next.to, a.salt);
      a.arriveDwell = next.dwell; a.arriveCoin = next.coin || 0;
    } else if (!a.house) wander(a, now);
  }
  let moving = false;
  if (a.path.length) {
    const [c, r] = a.path[0], tx = c + 0.5, tz = r + 0.5, dx = tx - a.x, dz = tz - a.z, dist = Math.hypot(dx, dz);
    const step = a.speed * dt * (1 + (((VOX.weather || {}).rain || {}).hurry || 0) * RAIN);   // in the rain everyone hurries
    if (dist <= step) {
      a.x = tx; a.z = tz; a.path.shift();
      if (!a.path.length && a.arriveCoin) { coin(a, a.arriveCoin); a.arriveCoin = 0; }
      if (!a.path.length && a.arriveDwell) { a.wait = now + a.arriveDwell; a.arriveDwell = 0; }
    } else { a.x += dx / dist * step; a.z += dz / dist * step; }
    if (dist > 1e-4) a.g.rotation.y = Math.atan2(dx, dz);
    moving = true;
  }
  a.moving += ((moving ? 1 : 0) - a.moving) * Math.min(1, dt * 8);
  const sw = Math.sin(t * 0.009 * a.speed * 3 + a.salt) * 0.7 * a.moving, U = a.g.userData;
  const st = U.stride == null ? 1 : U.stride;                       // a long skirt: shorter steps
  U.hipL.rotation.x = sw * st; U.hipR.rotation.x = -sw * st; U.shL.rotation.x = U.holdL ?? -sw * 0.8; U.shR.rotation.x = U.holdR ?? sw * 0.8;   // an arm that carries something stays put
  a.g.position.set(a.x, Math.abs(sw) * 0.03, a.z);
}

/* Sound by place and event (docs/view/VISTA_PLAN.md, A6; the isometric page's rules, docs/view/FX_PLAN.md stage 3).
   A ship that sails in owes the harbour a salute. She asks for it when she is 'salute.ask_s' seconds of sailing from
   her berth; the ambience fires it in its next clear quiet, starting no short sound while it waits (never over a song,
   at most once every two and a half minutes), and from her side of the picture. If she turns to go out before it is
   fired, the ask is withdrawn. Each gun throws a flash and a burst of powder smoke from her side that faces the eye,
   in time with its report, so the eye can find the sound. With no sound (?amb=0), or sound still waiting for a click,
   she fires all the same, seen only. The gun smoke is the salute's: smoke=0 does not take it away.
   The sound map (?sounds=1, key n): each short sound named on the picture at its place while it plays (at the edge
   if its place is off the picture; rooster and donkey at the foot), the harbour and the market ringed, and a corner
   saying how near the view is to each and on which side it is heard. Numbers in voxels.json, weather.boats.salute. */
const SALUTE = { asked: 0, fired: 0, guns: 0, seen: 0, withdrawn: 0, cued: 0 }, soundsNow = [], soundLog = [];
const SOUND_NAME = { gull: 'gaviotas', cry: 'pregón', creak: 'jarcia que cruje', rooster: 'gallo', donkey: 'burro', salute: 'salva', hammer: 'martillos', cart: 'carreta', dog: 'perro', drum: 'tambor del pregonero', bando: 'bando del pregonero', bell: 'campana de la catedral' };   // in Spanish, as the help line that offers it (Daniel, 2026-12-21, question 14)
let SOUNDMAP = Q.get('sounds') === '1', smCv = null;
window.__sound = { salute: SALUTE, log: soundLog };
if (AMB) Ambience.onSound = (kind, inS, len, place) => {
  const from = performance.now() + inS * 1000, ship = kind === 'salute' ? salutePending || saluteShip : null;
  if (kind === 'salute') { SALUTE.fired++; salutePending = null; place = ship ? 'ship' : 'harbour'; if (ship) for (let k = 0; k < 3; k++) gunsDue.push({ at: from + k * 2600, b: ship }); if (MUSIC && Music.cue && Music.cue(inS + len + 3, 30)) SALUTE.cued++; }   // the guns, then the town's music strikes up for the fleet (the music cues, VISTA_PLAN E)
  soundsNow.push({ kind, place, from, to: from + len * 1000, ship });
  if (soundsNow.length > 12) soundsNow.shift();
  const nr = window.__sound.near || {}, side = place === 'ship' ? nr.salutePan : place === 'market' ? nr.marketPan : place === 'harbour' ? nr.harbourPan : nr.places && nr.places[place] ? nr.places[place][1] : null;
  soundLog.push([kind, Math.round(from), Math.round(len * 1000), place || null, side == null ? null : +side.toFixed(2)]);   // the side it was heard on, -1..1 (tools/qa/sound3d.mjs)
  if (soundLog.length > 600) soundLog.shift();
};
function updateSalute(now) {
  if (saluteShip && !boats.includes(saluteShip) && !gunsDue.length) saluteShip = null;
  for (let i = gunsDue.length - 1; i >= 0; i--) if (now >= gunsDue[i].at) { const g = gunsDue.splice(i, 1)[0]; if (boats.includes(g.b)) fireGun(g.b); }
  if (now < saluteAsked + 500) return;                               // asked twice a second at most
  saluteAsked = now;
  if (salutePending && (salutePending.leaving || !boats.includes(salutePending))) {   // asked, not yet fired, and she is going out: withdrawn, never fired from a ship sailing away (studio QA, 2026-12-17)
    if (AMB) Ambience.salute(false);
    if (saluteShip === salutePending) saluteShip = null;
    salutePending = null; SALUTE.withdrawn++;
  }
  const askS = (BK().salute || {}).ask_s == null ? 15 : BK().salute.ask_s;
  for (const b of boats) {
    if (!b.salute) continue;
    if (b.leaving) { b.salute = false; continue; }                   // the salute limit kept her quiet all the way in: she goes without
    if (sailLeft(b) > askS * b.speed) continue;                      // she asks when 'ask_s' seconds of sailing from her berth, so the guns, which wait for a quiet, go off as she comes in
    if (AMB && Ambience.state() !== 'off' && Ambience.state() !== 'waiting') {   // heard (or muted): in the ambience's next clear quiet, which tells the page when (onSound)
      if (!Ambience.salute()) continue;
      salutePending = b;
    } else { for (let k = 0; k < 3; k++) gunsDue.push({ at: now + 1500 + k * 2600, b }); SALUTE.seen++; }   // no sound, or the sound still waits for a click: seen only (it showed nothing: studio QA)
    saluteShip = b; b.salute = false; SALUTE.asked++;
  }
}
function sailLeft(b) {                                               // tiles she still has to sail to her berth
  let d = 0, x = b.x, y = b.y;
  for (const p of b.path) { d += Math.hypot(p[0] - x, p[1] - y); x = p[0]; y = p[1]; }
  return d;
}
function fireGun(b) {                                                // one gun: a flash at her side and a burst of smoke that hangs and goes with the wind
  SALUTE.guns++;
  if (SHEET) return;                                                 // the guns' smoke is the salute's, not the chimneys': smoke=0 keeps it
  const G = BK().salute || {}, K = (VOX.weather || {}).smoke || {}, c = Math.cos(b.hd), s = Math.sin(b.hd), px = b.x + 0.5, pz = b.y + 0.5;
  let nx = -s, nz = c;
  if ((camera.position.x - px) * nx + (camera.position.z - pz) * nz < 0) { nx = -nx; nz = -nz; }   // the side the eye sees
  const along = (fxRand() - 0.5) * b.M.L * 0.45, hw = b.M.W / 2 + 0.04, y = -B + (G.port_y == null ? 0.3 : G.port_y);
  const x = px + c * along + nx * hw, z = pz + s * along + nz * hw;
  const drift = ((K.drift == null ? 0.25 : K.drift) + (K.drift_wind == null ? 0.9 : K.drift_wind) * WIND) * 0.6;
  bits.push({ x, y, z, vx: 0, vy: 0, vz: 0, g: 0, age: 0, life: 0.14, r0: 0.3, r1: 0.3, tone: 'flash' });
  for (let j = 0, n = G.puffs || 10; j < n; j++) {
    const out = (G.burst || 2.2) * (0.5 + 0.7 * fxRand()), sx = (fxRand() - 0.5) * 0.9;
    bits.push({ x, y, z, vx: nx * out + c * sx, vy: 0.1 + 0.25 * fxRand(), vz: nz * out + s * sx, wx: drift, wz: drift * 0.4, drag: G.drag || 1.6, g: 0,
      age: 0, life: (G.life || 4) * (0.7 + 0.6 * fxRand()), r0: 0.12, r1: (G.size || 0.6) * (0.7 + 0.6 * fxRand()), tone: 'gun' });
  }
}
function drawSoundMap(t) {
  if (!SOUNDMAP) { if (smCv) smCv.style.display = 'none'; return; }
  if (!smCv) { smCv = document.createElement('canvas'); smCv.id = 'soundmap'; smCv.style.cssText = 'position:absolute;left:0;top:0;pointer-events:none;z-index:4'; $('stageWrap').appendChild(smCv); }
  smCv.style.display = '';
  if (smCv.width !== SW || smCv.height !== SH) { smCv.width = SW; smCv.height = SH; }
  const W = SW, H = SH, g = smCv.getContext('2d');
  g.clearRect(0, 0, W, H);
  const scr = q => { v3.set(q[0], 0, q[1]).project(camera); return v3.z > 1 ? [(1 - v3.x) / 2 * W, H + 60] : [(v3.x + 1) / 2 * W, (1 - v3.y) / 2 * H]; };   // behind the eye: below the picture
  const pn = placeNear(), sideWord = v => v < -0.25 ? 'a la izquierda' : v > 0.25 ? 'a la derecha' : 'al centro';
  g.save();
  g.font = 'bold 16px monospace'; g.textAlign = 'left'; g.textBaseline = 'middle';
  const shipLine = pn.salutePan !== null && BOATS_ON ? ['nave    ' + pn.salute.toFixed(2) + '  ' + sideWord(pn.salutePan)] : [];
  const lines = ['MAPA DEL SONIDO (n lo oculta)'].concat(!AMB ? ['sin sonido en esta página (amb=0)'] : !FX ? ['sin lugares (fx=0): se oye como antes'].concat(shipLine)
    : ['puerto  ' + pn.harbour.toFixed(2) + '  ' + sideWord(pn.harbourPan), 'mercado ' + pn.market.toFixed(2) + '  ' + sideWord(pn.marketPan)].concat(shipLine)
      .concat(Object.keys(MOVING_PLACES).filter(k => pn.places[k] && pn.places[k][0] > 0.05).map(k => MOVING_PLACES[k].padEnd(8) + pn.places[k][0].toFixed(2) + '  ' + sideWord(pn.places[k][1]))));   // the moving places, when near
  const foot0 = H - 44, panelTop = foot0 - 24 - lines.length * 22, panelR = 12 + 360;   // above the help line
  g.fillStyle = 'rgba(12,10,16,0.72)'; g.fillRect(12, panelTop, 360, lines.length * 22 + 12);
  lines.forEach((l, i) => { g.fillStyle = i ? '#f3ead2' : '#e8b04a'; g.fillText(l, 22, foot0 - 12 - (lines.length - i) * 22 + 4); });
  const marks = (FX ? [['harbour', placeAt('harbour')], ['market', placeAt('market')]] : []).concat(saluteShip && BOATS_ON ? [['ship', placeAt('ship')]] : []);   // fx=0: the places are not used, so not marked (studio QA)
  for (const [k, q] of marks) {                                      // the places, marked even when quiet
    if (!q) continue;
    const [x, y] = scr(q);
    if (x < -20 || x > W + 20 || y < -20 || y > H + 20) continue;
    g.strokeStyle = k === 'ship' ? 'rgba(255,154,106,0.7)' : 'rgba(232,176,74,0.55)'; g.lineWidth = 2; g.setLineDash([6, 6]);
    g.beginPath(); g.arc(x, y, 26, 0, 2 * Math.PI); g.stroke(); g.setLineDash([]);
    g.fillStyle = k === 'ship' ? 'rgba(255,154,106,0.9)' : 'rgba(232,176,74,0.8)'; g.textAlign = 'center'; g.fillText({ harbour: 'puerto', market: 'mercado', ship: 'nave' }[k] || k, x, y + 40);
  }
  let foot = 0; const stack = {};
  for (let i = soundsNow.length - 1; i >= 0; i--) {
    const s = soundsNow[i];
    if (t > s.to + 600) { soundsNow.splice(i, 1); continue; }
    if (t < s.from) continue;
    const a = Math.min(1, (s.to + 600 - t) / 600), ph = ((t - s.from) % 900) / 900;
    const q = !FX && s.kind !== 'salute' ? null : s.place === 'ship' && s.ship && boats.includes(s.ship) ? [s.ship.x + 0.5, s.ship.y + 0.5] : s.place ? placeAt(s.place === 'ship' ? 'harbour' : s.place) : null;
    let x, y, ry;
    if (q) {
      const [px, py] = scr(q);
      x = Math.max(110, Math.min(W - 110, px)); ry = Math.max(30, Math.min(H - 30, py));   // off the picture: at its edge
      y = Math.max(30, ry - 56) - 34 * (stack[s.place] = (stack[s.place] || 0) + 1) + 34;   // two at one place: one above the other
    } else { x = W / 2; y = H - 80 - 34 * foot++; ry = y; }
    const label = '♪ ' + SOUND_NAME[s.kind];
    g.font = 'bold 20px monospace'; g.textAlign = 'center';
    const w = g.measureText(label).width + 20;
    if (x - Math.max(w / 2, 44) < panelR + 8) {                       // never over the corner panel: lifted above it (studio QA, 2026-12-17)
      if (ry + 44 > panelTop - 8) ry = panelTop - 52;
      if (y + 15 > panelTop - 8) y = Math.min(ry - 56, panelTop - 23);
    }
    g.globalAlpha = a * (1 - ph);
    g.strokeStyle = '#ffffff'; g.lineWidth = 3; g.beginPath(); g.arc(x, ry, 30 + 14 * ph, 0, 2 * Math.PI); g.stroke();
    g.globalAlpha = a;
    g.fillStyle = 'rgba(12,10,16,0.8)'; g.fillRect(x - w / 2, y - 15, w, 30);
    g.fillStyle = s.kind === 'salute' ? '#ff9a6a' : '#ffffff'; g.fillText(label, x, y);
  }
  g.restore();
}

/* ---------------------------------------------------------------- labels, HUD */
/* Labels: one rule for every bubble, name tag and money number (studio QA of A1, 2026-12-17: they ran over each
   other and off the picture). Each frame they are laid out in order, each in the room the ones before it left:
   the followed person's bubble, then the other bubbles oldest first (a line already up keeps its place), then the
   name tags, nearest first, then the money numbers, oldest first. Everything is kept whole inside the picture. A
   bubble that would land on another is lifted above it, its pointer drawn longer, as far as camera.label_lift
   pixels; with no room it waits its turn, its time held, as the isometric page's queue does, and gives up after
   camera.label_wait seconds (the card still carries the line). A tag with no room is not drawn (a bubble carries
   its speaker's name), and a money number waits, then rises over its own house's bubble if there is one. */
const v3 = new THREE.Vector3(), LBL_M = 6;                            // the margin kept from the picture's edges, in pixels
let lblBoxes = [];
function onScreen(a, lift) {                                         // where a point over someone's head falls in the picture, or null
  v3.set(a.x, a.g.userData.top + lift, a.z).project(camera);
  if (v3.z > 1 || Math.abs(v3.x) > 1.1 || Math.abs(v3.y) > 1.1) return null;
  return [(v3.x + 1) / 2 * SW, (1 - v3.y) / 2 * SH];
}
function lblHit(r) { for (const b of lblBoxes) if (r[0] < b[2] && r[2] > b[0] && r[1] < b[3] && r[3] > b[1]) return b; return null; }
function lblSize(el) {                                               // its size does not depend on where it stands (max-content), so it is read once per text
  if (!el._sz) { el.classList.remove('hide'); el._sz = [el.offsetWidth, el.offsetHeight]; }
  return el._sz;
}
function lblShow(el, x, y) { el.classList.remove('hide'); el.style.left = x + 'px'; el.style.top = y + 'px'; }
/* What the isometric page told the viewer that this one did not (studio QA of A1, finding 4; Daniel, 2026-12-18:
   all four). A speaker's mood mark over the head for camera.mood_s seconds (camera.moods: mark and colour), under
   the bubble. A line whose speaker is out of the picture, or too far from the follow camera to be shown, is a
   caption at the picture's foot, one at a time, oldest first, the others' time held as a bubble's is. The followed
   person's tag says what they are about and stands under their feet, clear of their bubble. (A bankrupt house's
   people washed out: updatePeople.) */
const MKH = 22;                                                      // the mood mark's size, in pixels (.mood)
let capEl = null, capA = null;
function renderLabels(now, dt) {
  const near = camera.position.distanceTo(controls.target) < 90, C = VOX.camera || {}, MOODS = C.moods || {};
  const LIFT = C.label_lift == null ? 110 : C.label_lift, WAIT = (C.label_wait == null ? 12 : C.label_wait) * 1000;
  lblBoxes = [];
  const bubbles = [], tags = [], marks = [], offs = [];
  for (const a of actors.values()) {                               // a name shows only near the eye: no tags through walls
    const close = near && Math.hypot(a.x - camera.position.x, a.z - camera.position.z) < 28, mine = follow && a === followed;
    const said = a.bubble && now < a.bubbleUntil && !(a.notable && a.bubbleUntil !== Infinity && (!dayHour() || (DAY_FORCED == null && DAYP >= (a.lineTo == null ? DUSK : a.lineTo))));   // the notables are moved before the frame's hour is set: this frame's hour takes a line down at dusk or at its hour's end, not the next
    a.bubbleUp = false; a.markUp = false; a._mk = false;
    if (a.in) { if (a.tag) a.tag.classList.add('hide'); if (a.bubble) a.bubble.classList.add('hide'); if (a.moodEl) a.moodEl.classList.add('hide'); continue; }
    const seen = !follow || mine || close;
    const m = seen && a.mood && now < a.moodUntil && (!a.notable || said) ? MOODS[a.mood] : null, mp = m ? onScreen(a, 0.3) : null;
    if (mp) { marks.push({ a, p: mp, m, mine }); a._mk = true; } else if (a.moodEl) a.moodEl.classList.add('hide');
    if (a.bubble) {
      if (a.bubble._main !== mine) { a.bubble._main = mine; a.bubble.classList.toggle('main', mine); a.bubble._sz = null; }
      const p = said && seen ? onScreen(a, 0.3) : null;
      if (p) bubbles.push({ a, p, mine });
      else { a.bubble.classList.add('hide'); if (said) offs.push(a); }   // said, but not in the picture: a caption
    }
    if (a.tag) { if (close || mine) tags.push({ a, mine, d: Math.hypot(a.x - camera.position.x, a.z - camera.position.z) }); else a.tag.classList.add('hide'); }
  }
  if (capA && !offs.includes(capA)) capA = null;                     // the caption keeps its line while that line is up and its speaker still out of view
  if (!capA && offs.length) capA = offs.reduce((u, v) => (v.saidAt < u.saidAt ? v : u));
  if (!capEl) { capEl = document.createElement('div'); capEl.className = 'bubble cap hide'; $('labels').appendChild(capEl); }
  if (capA) {
    if (capEl._a !== capA || capEl._at !== capA.saidAt) { capEl.innerHTML = capA.bubble.innerHTML; capEl._sz = null; capEl._a = capA; capEl._at = capA.saidAt; }
    const [w, h] = lblSize(capEl), y = SH - 14 - (helpOn ? 30 : 0);   // over the help line while it shows
    lblShow(capEl, SW / 2, y); lblBoxes.push([SW / 2 - w / 2, y - h, SW / 2 + w / 2, y]);
  } else capEl.classList.add('hide');
  for (const a of offs) if (a !== capA && a.bubbleUntil !== Infinity && (a.bubbleWait = (a.bubbleWait || 0) + dt * 1000) < WAIT) a.bubbleUntil = lineUntil(a, now, a.bubbleUntil + dt * 1000);   // waiting for the caption: its time held, as a bubble waiting for room
  const mt = tags.find(t => t.mine);
  if (mt && !bubbles.some(u => u.mine)) placeTag(mt);              // the followed one's tag, under the feet, before the others' bubbles take the room (with a bubble up: just after it, below)
  bubbles.sort((u, v) => (v.mine - u.mine) || (u.a.saidAt - v.a.saidAt));
  for (const b of bubbles) {
    const a = b.a, el = a.bubble, [w, h] = lblSize(el);
    const x = Math.max(w / 2 + LBL_M, Math.min(SW - w / 2 - LBL_M, b.p[0]));
    let y = Math.min(b.p[1] - (a._mk ? MKH + 12 : 0), SH - LBL_M), flat = false;   // y: the foot of the box; the pointer runs 9 px further down to the head, or to the mood mark over it
    if (y - h < LBL_M) { y = h + LBL_M; flat = true; }              // a head at the top of the picture: the box comes down over it, with no pointer
    let lift = 0, r = [x - w / 2, y - h, x + w / 2, y + (flat ? 0 : 9)], hitB;   // its box, and its pointer while it is not lifted
    while ((hitB = lblHit(r)) && !flat) {                            // lift it clear of what is already there; a long pointer may cross other things
      lift = y - hitB[1] + 2;
      r = [x - w / 2, y - lift - h, x + w / 2, y - lift];
      if (lift > LIFT || r[1] < LBL_M) break;
    }
    if (hitB && !b.mine) {                                           // no room: it waits its turn, its time held
      el.classList.add('hide');
      if (a.bubbleUntil !== Infinity && (a.bubbleWait = (a.bubbleWait || 0) + dt * 1000) < WAIT) a.bubbleUntil = lineUntil(a, now, a.bubbleUntil + dt * 1000);   // a notable's not past its hour
      continue;
    }
    lblShow(el, x, y - lift);
    el.style.setProperty('--px', Math.max(10, Math.min(w - 10, b.p[0] - x + w / 2)) + 'px');
    el.style.setProperty('--tail', lift + 'px');
    el.classList.toggle('flat', flat);
    lblBoxes.push([x - w / 2, y - lift - h, x + w / 2, y - lift + (flat ? 0 : 9)]);
    a.bubbleUp = y - lift - h;                                       // for a money number of the same house
    if (b.mine && mt) placeTag(mt);                                  // their tag gives way to their own bubble (a head at the top: the bubble comes down over the feet)
  }
  for (const k of marks) {                                         // the mood marks, over the head and under the bubble
    const a = k.a; let el = a.moodEl;
    if (!el) { el = a.moodEl = document.createElement('div'); el.className = 'mood hide'; $('labels').appendChild(el); }
    if (el._m !== a.mood) { el._m = a.mood; el.textContent = k.m[0]; el.style.background = k.m[1]; }
    const x = Math.max(MKH / 2 + LBL_M, Math.min(SW - MKH / 2 - LBL_M, k.p[0]));
    const y = Math.max(MKH + LBL_M, Math.min(SH - LBL_M, k.p[1] + Math.sin(now / 300 + a.salt) * 2)), r = [x - MKH / 2, y - MKH, x + MKH / 2, y];   // it bobs, as on the isometric page
    if (lblHit(r)) { el.classList.add('hide'); continue; }      // even the followed one's: their bubble has the head
    lblShow(el, x, y); lblBoxes.push(r); a.markUp = y - MKH;
  }
  tags.sort((u, v) => u.d - v.d);
  for (const t of tags) if (!t.mine) placeTag(t);
}
function placeTag(t) {
  const a = t.a, el = a.tag, txt = t.mine && a.doing ? a.name + ' — ' + a.doing : a.name;   // the followed one's tag says what they are about
  if (el._txt !== txt) { el._txt = txt; el.textContent = txt; el._sz = null; }
  if (!t.mine && a.bubbleUp !== false) { el.classList.add('hide'); return; }   // the bubble carries the name while it shows
  const [w, h] = lblSize(el);
  let p, y;
  if (t.mine) { p = onScreen(a, -a.g.userData.top); y = p && Math.min(SH - LBL_M, p[1] + 4 + h); }   // under the feet, as on the isometric page: the head is the bubble's
  else { p = onScreen(a, 0.15); y = p && (a.markUp !== false ? Math.min(p[1], a.markUp - 2) : p[1]); }   // over the mood mark when one is up
  if (!p || y - h < LBL_M || y > SH - LBL_M) { el.classList.add('hide'); return; }
  const x = Math.max(w / 2 + LBL_M, Math.min(SW - w / 2 - LBL_M, p[0])), r = [x - w / 2, y - h, x + w / 2, y];
  if (lblHit(r)) { el.classList.add('hide'); return; }
  lblShow(el, x, y); lblBoxes.push(r);
}
function showHelp() {                                                // the help line, for camera.help_s seconds; h brings it back
  const el = $('help');
  if (BARE) { el.classList.add('hide'); return; }                    // the picture alone (panel=0, the contact sheet): no help over it
  el.classList.remove('faded'); clearTimeout(showHelp.t); helpOn = true;
  showHelp.t = setTimeout(() => { el.classList.add('faded'); helpOn = false; }, ((VOX.camera || {}).help_s || 10) * 1000);
}
let helpOn = false;
let fps = 0;
/* The screen (docs/view/VISTA_PLAN.md, A1): what the isometric page told the viewer, told here. All of it is read from
   the turn's state; nothing is worked out in the page but the week of the year. Spanish, and names, never ids. */
const fmt = n => Math.round(n || 0).toLocaleString('es-CO');
let online = true;
function renderHud() {
  if (BARE) { $('help').classList.add('hide'); return; }
  const s = state || {}, c = s.city;
  if (c && s.turn) {
    if (s.year) $('week').textContent = 'Anno Domini ' + s.year + (SEAT ? ' · vuelta ' : ' · turno ') + s.turn + (s.wall ? ' · muralla ' + s.wall.built + '/' + s.wall.total + ' lienzos' : '');   // the 1586 start: the simulation's own year
    else $('week').textContent = 'Anno Domini ' + (1600 + Math.floor((s.turn - 1) / 52)) + ' · semana ' + (((s.turn - 1) % 52) + 1) + ' · turno ' + s.turn;
    $('cPop').textContent = fmt(c.population);
    const hap = c.happiness || 0, hapEl = $('cHap');
    hapEl.textContent = Math.round(hap * 100) + '%';
    hapEl.style.color = hap >= 0.55 ? 'var(--good)' : hap >= 0.4 ? 'var(--warn)' : 'var(--bad)';
    $('cTre').textContent = fmt(c.treasury) + (SEAT ? ' pesos' : ' PoE');   // the seat's page says vuelta and pesos (docs/view/SEAT_STORY_PLAN.md, T6)
    $('cTax').textContent = ((c.tax || 0) * 100).toFixed(1) + '%';
    const f = s.fleets || {};
    $('cSea').textContent = (f.sailing || 0) + (f.attacked ? ' (' + f.attacked + ' atacadas)' : '');
    $('cBk').textContent = (c.bankrupt || 0) + ' / ' + (c.houses || 0);
  }
  const sound = (AMB || MUSIC) ? ({ waiting: ' · ♪ clic para oír', muted: ' · ♪ en silencio' }[(MUSIC ? Music : Ambience).state()] || '') : '';
  $('statusText').textContent = !online ? 'sin conexión con el servidor'
    : (ended ? ended : SEAT ? 'la vuelta espera tu sello' : paused ? 'en pausa' : 'en vivo') + (follow && followed ? ' · siguiendo a ' + followed.name : '') + sound + (SHOW_FPS ? ' · ' + fps + ' fps' : '');
  document.body.classList.toggle('paused', paused || !online);
}
let tickerWas = '';
function renderTurn(s) {                                             // once a turn: the ticker and the deals. Not from renderHud, which a key or the frame counter also calls: writing the ticker again would start its run over
  if (BARE) return;
  const parts = [];
  for (const p of s.prices || []) {
    const cls = p.pct > 0 ? 'up' : p.pct < 0 ? 'down' : '';
    parts.push('<span>' + esc(p.name) + ' <b>' + (+p.price).toFixed(2) + '</b> <i class="' + cls + '">' + (p.pct > 0 ? '▲' : p.pct < 0 ? '▼' : '') + Math.abs(p.pct) + '%</i></span>');
  }
  for (const e of s.events || []) parts.push('<span class="ev">✦ ' + esc(SEAT ? String(e).replace(/\bPoE\b/g, 'pesos') : e) + '</span>');   // the seat's page says pesos
  const html = parts.join('');
  if (html !== tickerWas) { tickerWas = html; const tk = $('ticker'); tk.innerHTML = html; tk.style.animationDuration = Math.max(40, parts.length * 6) + 's'; }
  $('dealList').innerHTML = (s.trades || []).map(t =>
    '<div><b>' + esc(t.seller) + '</b> → ' + esc(t.buyer) + ': ' + esc(t.qty) + ' ' + esc(t.good) + ' a ' + (+t.price).toFixed(2) + '</div>').join('') || '—';
}
function addCard(t) {                                                // a thought in the side panel: who, in what mood, what they say, what they mean to do, and whether their order was taken
  if (BARE || !t.voice) return;
  const feed = $('feed'), el = document.createElement('div');
  el.className = 'card ' + String(t.mood || '').replace(/[^a-záéíóúñ]/gi, '');
  el.innerHTML = '<div class="head"><span class="name">' + esc(t.name) + '</span><span>' + esc(t.mood) + ' · T' + esc(t.turn) + '</span></div>' +
    '<div class="voice">«' + esc(t.voice) + '»</div>' + (t.plan && !SEAT ? '<div class="plan"><b>Plan:</b> ' + esc(t.plan) + '</div>' : '') +
    (t.action_result ? '<div class="plan order ' + (t.action_applied ? 'ok' : 'no') + '">' + (t.action_applied ? '⚑ Orden: ' : '✗ Orden rechazada: ') + esc(t.action_result) + '</div>' : '');
  feed.prepend(el);
  while (feed.children.length > 6 || (feed.children.length > 1 && feed.scrollHeight > feed.clientHeight)) feed.lastChild.remove();   // only whole cards: the oldest goes when it no longer fits
}
/* Money numbers: when a house reaches the market, what the turn brought it or cost it rises over its head (over its
   bubble, if one is up) and fades. Never more than three close together. One waits until its place is clear of
   every label already drawn, for up to coin_wait seconds, and only then starts to rise (see the labels above). */
const coins = [];
function coin(a, flow) {
  if (BARE || Q.get('labels') === '0' || a.in) return;
  let near = 0;
  for (const q of coins) if (Math.abs(q.a.x - a.x) + Math.abs(q.a.z - a.z) < 4) near++;
  if (near >= 3) return;
  const el = document.createElement('div');
  el.className = 'coin hide'; el.textContent = (flow > 0 ? '+' : '') + fmt(flow); el.style.color = flow >= 0 ? '#f2c14e' : '#ff6b6b';
  $('labels').appendChild(el);
  coins.push({ a, el, life: 1.8, lift: 8, wait: (((VOX.camera || {}).coin_wait) || 3), up: false });
}
function renderCoins(dt) {
  for (let i = 0; i < coins.length; i++) {                           // oldest first: a number already rising keeps its place
    const q = coins[i], el = q.el, p = q.a.in ? null : onScreen(q.a, 0.3);
    if (q.up) { q.life -= dt; q.lift += 26 * dt; } else q.wait -= dt;
    if (q.life <= 0 || q.wait <= 0) { el.remove(); coins.splice(i--, 1); continue; }
    if (!p) { el.classList.add('hide'); continue; }
    const top = v => (v === false || v === undefined ? Infinity : v), [w, h] = lblSize(el), base = Math.min(p[1], top(q.a.bubbleUp), top(q.a.markUp));   // over its house's bubble or mood mark
    const x = Math.max(w / 2 + LBL_M, Math.min(SW - w / 2 - LBL_M, p[0]));
    let y = Math.min(SH - LBL_M, base - q.lift), r = [x - w / 2, y - h, x + w / 2, y], hitB;
    if (!q.up && lblHit(r)) { el.classList.add('hide'); continue; }   // not yet: its place is taken
    for (let k = 0; k < 6 && (hitB = lblHit(r)); k++) { y = hitB[1] - 2; r = [x - w / 2, y - h, x + w / 2, y]; }   // rising, and a label came up in its way: over it
    if (r[1] < LBL_M || hitB) { el.classList.add('hide'); continue; }
    q.up = true;
    lblShow(el, x, y); el.style.opacity = Math.min(1, q.life); lblBoxes.push(r);
  }
}

/* ---------------------------------------------------------------- turns */
async function step() {
  if (stepping || ended) return;
  stepping = true;
  try {
    const s = await getJSON('/api/spectate/step?since=' + lastThoughtId, { method: 'POST' });
    if (s.ended) { ended = s.error || 'partida terminada'; paused = true; }
    else if (!s.error) applyState(s, false);
    online = true;
  } catch (e) { online = false; }                                    // the server is away; try again next turn
  renderHud();
  stepping = false;
  turnStart = performance.now();
  if (SEAT) seatDay = turnStart;                                     // the sealed turn's day: from mid-morning round to mid-morning
}
if (SEAT) window.Vista3D = {                                         // for the desk (static/seat.js): the turn, and whose head the eye keeps to
  step: () => step(),
  followHouse(name) { seatHouse = name || null; if (seatHouse && !follow) setFollow(true); renderHud(); },
  // for the seat's marks on the map (static/seat/places.js; docs/view/SEAT_UI_PLAN.md, S3): the page's own things to read, the eye, a call a frame
  kit: () => ({ THREE, scene, camera, controls, canvas: renderer.domElement, map: MAP, vs: VS, sprites: SPR, vox: VOX, city: cityMesh, heightOf }),
  look(c, r, dist) {                                                 // the eye to a tile, from the side it looks from now; it stops following
    const d = camera.position.clone().sub(controls.target), far = d.length() || 1, steep = d.y / far > 0.35;
    setFollow(false); look(c + 0.5, r + 0.5, dist || Math.min(60, Math.max(22, far)), steep ? d.normalize() : null);
  },
  follow(on) { setFollow(!!on); renderHud(); },
  eachFrame(fn) { frameHooks.push(fn); },
};
const frameHooks = [];                                               // what the seat draws over the picture, after each frame
async function pollThoughts() {
  try { const d = await getJSON('/api/spectate/thoughts?since=' + lastThoughtId); takeThoughts(d.thoughts); } catch (e) { /* away */ }
}

/* ---------------------------------------------------------------- inside a building (plan D) */
/* ?room=<house id or name>[&b=<n>]: the inside of one of a house's works, drawn from /api/spectate/house/<id> (read from
   the turn log) after the approved rooms concepts (studio/voxels.json concept_rooms, _food, _works; Daniel, 2026-12-21).
   A doll's-house cutaway: the two far walls stand, the near two are cut away. Goods stand as lots on plank platforms, a
   piece for every so many units; the house's cash is one iron-bound chest; the works' places for hands are filled as its
   hands are, the rest left empty; what was made this turn stands on its own bench by the door. No city, no turns. */
const HALL_Q = Q.get('hall');                                        // ?hall=cabildo|gobernador: the Cabildo's chamber or the Governor's hall, drawn as a room
const WORK_Q = /^(farm|mill|workshop):[a-z_]+$/.test(Q.get('work') || '') ? Q.get('work') : null;   // ?work=workshop:tobacco: a made-up works (/api/spectate/sample), for a room no house holds yet
const ROOM_Q = Q.get('room') || (HALL_Q ? 'sala:' + HALL_Q : null) || (WORK_Q ? 'muestra:' + WORK_Q : null);
let ROOM = null, roomB = Math.max(0, parseInt(Q.get('b') || '0', 10) || 0), roomFigs = [], roomMesh = null, roomGeo = null;
const RO = 1.5;                                                       // the room's far corner on its board
function rb(u0, y0, v0, u1, y1, v1, col, jit = 0) { box(RO + Math.min(u0, u1), Math.min(y0, y1), RO + Math.min(v0, v1), RO + Math.max(u0, u1), Math.max(y0, y1), RO + Math.max(v0, v1), col, jit); }
function roomKind(r) { const K = VOX.props.room.kinds; return Object.assign({}, K[r.type] || K.mill, K[r.type + ':' + r.chain] || {}); }
function roomSize(r) { return roomKind(r).size || VOX.props.room.size; }
function goodLook(g) { const R = VOX.props.room; return R.goods[g] || R.default_good; }
function darker(col, k = 0.25) { return '#' + new THREE.Color(col).lerp(new THREE.Color('#1a120c'), k).getHexString(); }
function ownerCol(name, i) { const O = VOX.props.room.owners; return i === 0 ? O[0] : O[1 + hash(name || '') % (O.length - 1)]; }

function piece(g, u, v, y, s, salt) {                                 // one piece of a good, in a cell s across, standing on y; the height to stack the next on (0: not stacked)
  const L = goodLook(g), c = L.col, c2 = L.col2 || darker(c), R = VOX.props.room, j = ((salt % 5) - 2) * 0.012;
  const at = (a, b, w, hgt, d, col, dy = 0) => rb(u + a - w / 2, y + dy, v + b - d / 2, u + a + w / 2, y + dy + hgt, v + b + d / 2, col, j);
  switch (L.form) {
    case 'bale': at(0, 0, s * 0.9, s * 0.58, s * 0.72, c); at(0, 0, s * 0.92, s * 0.05, s * 0.74, R.rope, s * 0.28); at(0, 0, s * 0.6, s * 0.04, s * 0.42, c2, s * 0.58); return s * 0.62;   // sacking, one cord about it, the fibre at its mouth (studio QA rooms, finding 5)
    case 'bundle': at(0, 0, s * 0.95, s * 0.42, s * 0.5, c); at(0, 0, s * 0.95, s * 0.12, s * 0.5, darker(c, 0.15), s * 0.42); at(0, 0, s * 0.08, s * 0.56, s * 0.54, c2); return s * 0.54;
    case 'roll': at(0, -s * 0.15, s * 0.85, s * 0.24, s * 0.24, c); at(0, s * 0.15, s * 0.85, s * 0.24, s * 0.24, darker(c, 0.1)); return s * 0.24;
    case 'sack': at(0, 0, s * 0.62, s * 0.56, s * 0.62, c); at(0, 0, s * 0.4, s * 0.1, s * 0.4, darker(c, 0.15), s * 0.56); at(0, 0, s * 0.2, s * 0.08, s * 0.2, c2, s * 0.66); return s * 0.66;
    case 'pouch': at(0, 0, s * 0.36, s * 0.3, s * 0.36, R.sacking); at(0, 0, s * 0.2, s * 0.06, s * 0.2, c, s * 0.3); return s * 0.36;
    case 'jar': at(0, 0, s * 0.44, s * 0.5, s * 0.44, c); at(0, 0, s * 0.54, s * 0.2, s * 0.54, c, s * 0.12); at(0, 0, s * 0.24, s * 0.12, s * 0.24, darker(c, 0.2), s * 0.5); return 0;
    case 'crock': at(0, 0, s * 0.5, s * 0.46, s * 0.5, c); at(0, 0, s * 0.42, s * 0.06, s * 0.42, c2, s * 0.46); return 0;
    case 'cask': at(0, 0, s * 0.56, s * 0.72, s * 0.56, c); at(0, 0, s * 0.62, s * 0.08, s * 0.62, R.iron, s * 0.14); at(0, 0, s * 0.62, s * 0.08, s * 0.62, R.iron, s * 0.52); at(0, 0, s * 0.44, s * 0.03, s * 0.44, darker(c), s * 0.72); return s * 0.75;
    case 'bolt': at(0, 0, s * 0.95, s * 0.3, s * 0.3, c); at(s * 0.48, 0, s * 0.04, s * 0.18, s * 0.18, darker(c, 0.15), s * 0.06); return s * 0.3;
    case 'folded': for (let k = 0; k < 3; k++) at(0, 0, s * 0.7, s * 0.1, s * 0.56, k % 2 ? c2 : c, k * s * 0.1); return s * 0.3;
    case 'crate': at(0, 0, s * 0.72, s * 0.6, s * 0.72, c); at(0, 0, s * 0.74, s * 0.08, s * 0.74, c2, s * 0.26); return s * 0.6;
    case 'cake': at(0, 0, s * 0.56, s * 0.16, s * 0.56, c); at(0, 0, s * 0.4, s * 0.04, s * 0.4, darker(c, 0.1), s * 0.16); return s * 0.2;
    case 'loaf': at(0, 0, s * 0.5, s * 0.26, s * 0.42, c); at(0, 0, s * 0.36, s * 0.06, s * 0.3, darker(c, 0.15), s * 0.26); return 0;
    case 'slab': at(0, 0, s * 0.8, s * 0.14, s * 0.5, c); at(0, 0, s * 0.8, s * 0.04, s * 0.5, '#e8d8c8', s * 0.14); return s * 0.18;
    case 'basket': at(0, 0, s * 0.7, s * 0.34, s * 0.7, c); at(0, 0, s * 0.56, s * 0.04, s * 0.56, c2, s * 0.32); return 0;
    case 'bar': for (let k = 0; k < 3; k++) at(-s * 0.16 + k * s * 0.16, 0, s * 0.12, s * 0.09, s * 0.36, k % 2 ? darker(c, 0.08) : c); return s * 0.09;
    case 'coin': at(0, 0, s * 0.26, s * 0.16, s * 0.26, c); at(s * 0.2, s * 0.1, s * 0.22, s * 0.1, s * 0.22, darker(c, 0.08)); return 0;
    case 'heap': at(0, 0, s * 0.9, s * 0.18, s * 0.8, c); at(0, 0, s * 0.62, s * 0.16, s * 0.56, darker(c, 0.06), s * 0.18); at(0, 0, s * 0.32, s * 0.14, s * 0.3, c, s * 0.34); return 0;
    case 'logs': at(0, -s * 0.18, s * 1.0, s * 0.32, s * 0.32, c); at(0, s * 0.18, s * 1.0, s * 0.32, s * 0.32, darker(c, 0.1)); at(s * 0.5, -s * 0.18, s * 0.02, s * 0.24, s * 0.24, '#c09a68', s * 0.04); return s * 0.32;
    case 'planks': at(0, 0, s * 1.0, s * 0.1, s * 0.6, c); at(0, 0, s * 1.0, s * 0.02, s * 0.6, darker(c, 0.1), s * 0.1); return s * 0.12;
    case 'bricks': at(0, 0, s * 0.8, s * 0.34, s * 0.52, c); at(0, 0, s * 0.82, s * 0.03, s * 0.54, '#d8c8b0', s * 0.16); return s * 0.34;
    case 'tiles': at(0, 0, s * 0.8, s * 0.22, s * 0.5, c); at(0, -s * 0.12, s * 0.8, s * 0.06, s * 0.1, darker(c, 0.12), s * 0.22); at(0, s * 0.12, s * 0.8, s * 0.06, s * 0.1, darker(c, 0.12), s * 0.22); return s * 0.22;
    case 'blocks': at(0, 0, s * 0.62, s * 0.5, s * 0.62, c); return s * 0.5;
    case 'beast': beast(u, v, s * 1.5, c, 1); return 0;
    default: at(0, 0, s * 0.7, s * 0.6, s * 0.7, c); return s * 0.6;
  }
}
function beast(u, v, len, col, dir, alongV, mule) {                    // an ox or a mule: legs, a barrel body, the neck and a lowered head, horns or ears, a tail; dir: which way it faces along its length
  const w = len * 0.4, legH = len * 0.4, bodyH = len * 0.36, hl = len * 0.3, lg = len * 0.12, dk = darker(col, 0.2);
  const put = (a0, y0, b0, a1, y1, b1, c) => alongV ? rb(u + b0, y0, v + a0, u + b1, y1, v + a1, c) : rb(u + a0, y0, v + b0, u + a1, y1, v + b1, c);
  const f = a => dir > 0 ? a : -a, span = (a0, a1) => [Math.min(f(a0), f(a1)), Math.max(f(a0), f(a1))];
  let [a0, a1] = span(-len / 2, len / 2);
  put(a0, legH + bodyH * 0.15, -w / 2, a1, legH + bodyH, w / 2, col);                       // the barrel
  [a0, a1] = span(-len / 2 + 0.06, len / 2 - 0.06); put(a0, legH - 0.02, -w * 0.36, a1, legH + bodyH * 0.2, w * 0.36, dk);   // the belly
  for (const a of [-len / 2 + 0.05, len / 2 - 0.05 - lg]) for (const b of [-w / 2 + 0.02, w / 2 - 0.02 - lg]) { [a0, a1] = span(a, a + lg); put(a0, 0, b, a1, legH + 0.02, b + lg, dk); }
  if (!mule) { [a0, a1] = span(len / 2 - 0.3, len / 2 - 0.08); put(a0, legH + bodyH, -w * 0.3, a1, legH + bodyH * 1.18, w * 0.3, col); }   // the ox's hump
  [a0, a1] = span(len / 2 - 0.04, len / 2 + hl * 0.5); put(a0, legH + bodyH * 0.45, -w * 0.28, a1, legH + bodyH * (mule ? 1.25 : 0.95), w * 0.28, col);   // the neck
  [a0, a1] = span(len / 2 + hl * 0.3, len / 2 + hl * 1.05); put(a0, legH + bodyH * (mule ? 0.7 : 0.3), -w * 0.3, a1, legH + bodyH * (mule ? 1.3 : 0.95), w * 0.3, col);   // the head, low on the ox
  [a0, a1] = span(len / 2 + hl * 0.85, len / 2 + hl * 1.12); put(a0, legH + bodyH * (mule ? 0.7 : 0.3), -w * 0.24, a1, legH + bodyH * (mule ? 0.98 : 0.6), w * 0.24, mule ? '#8a7a6a' : '#c8b8a0');   // the muzzle
  [a0, a1] = span(len / 2 + hl * 0.4, len / 2 + hl * 0.55);
  if (mule) for (const b of [-w * 0.24, w * 0.16]) put(a0, legH + bodyH * 1.3, b, a1, legH + bodyH * 1.75, b + 0.06, col);   // the mule's long ears
  else put(a0, legH + bodyH * 0.9, -w * 0.6, a1, legH + bodyH * 1.02, w * 0.6, '#e6dcc4');   // the ox's horns
  [a0, a1] = span(-len / 2 - 0.04, -len / 2); put(a0, legH * 0.4, -0.03, a1, legH + bodyH * 0.9, 0.03, dk);   // the tail
}
function platform(u0, v0, u1, v1) {                                  // planks laid across two timbers (not pallets: studio QA 2026-12-21, finding 3)
  const R = VOX.props.room, along = u1 - u0 >= v1 - v0;
  for (const t of [0.12, 0.88]) {
    if (along) rb(u0, 0, v0 + (v1 - v0) * t - 0.05, u1, 0.06, v0 + (v1 - v0) * t + 0.05, R.wood_dark);
    else rb(u0 + (u1 - u0) * t - 0.05, 0, v0, u0 + (u1 - u0) * t + 0.05, 0.06, v1, R.wood_dark);
  }
  rb(u0, 0.06, v0, u1, 0.1, v1, R.wood, 0.02);
  return 0.1;
}
function lot(g, qty, u0, v0, cols, rows, full, owner, most) {               // a good's lot: its pieces in rows on a platform, stacked; full: the qty that fills it (a bodega's bay)
  const R = VOX.props.room, L = goodLook(g), s = 0.42, max = most || R.lots.max_pieces, n = Math.max(1, Math.min(max, Math.ceil(qty / (full ? full / max : L.per))));
  if (!full) { cols = Math.min(cols, n); rows = Math.min(rows, Math.ceil(n / cols)); }   // a small lot on a small platform (a bodega's bay keeps its size: its fill is what it shows)
  const y0 = L.form === 'beast' ? 0 : platform(u0, v0, u0 + cols * s + 0.06, v0 + rows * s + 0.06);
  let top = y0, k = 0;
  for (let layer = 0; k < n && layer < 6; layer++) {
    let h = 0;
    for (let i = 0; i < rows && k < n; i++) for (let j = 0; j < cols && k < n; j++, k++) h = Math.max(h, piece(g, u0 + 0.03 + (j + 0.5) * s, v0 + 0.03 + (i + 0.5) * s, top, s, hash(g + k)));
    if (!h) break;                                                    // jars, baskets, heaps: one layer
    top += h;
  }
  if (owner) {                                                       // the owner's awning over the lot on two posts, its front edge hanging (the second rooms concept): the goods show under it
    const t = Math.max(top + 0.3, 1.0), u1 = u0 + cols * s + 0.06, v1 = v0 + rows * s + 0.06, va = Math.max(v0 - 0.04, v1 - 0.7);
    for (const u of [u0 - 0.04, u1 - 0.02]) rb(u, 0, v1, u + 0.06, t, v1 + 0.06, VOX.props.room.wood_dark);
    rb(u0 - 0.06, t, va, u1 + 0.06, t + 0.04, v1 + 0.08, owner, 0.01);   // over the front of the lot only, so its goods show behind (a large lot read as a flat roof)
    rb(u0 - 0.06, t - 0.16, v1 + 0.06, u1 + 0.06, t + 0.04, v1 + 0.1, darker(owner, 0.12));
  }
  return n;
}
function stool(u, v) {                                               // a seat at the person's knee (props.room.scale)
  const R = VOX.props.room, y = R.scale.seat;
  rb(u - 0.13, y - 0.05, v - 0.13, u + 0.13, y, v + 0.13, R.wood);
  for (const a of [-0.11, 0.07]) for (const b of [-0.11, 0.07]) rb(u + a, 0, v + b, u + a + 0.04, y - 0.05, v + b + 0.04, R.wood_dark);
}
function table(u0, v0, u1, v1, h = VOX.props.room.scale.table) {
  const R = VOX.props.room;
  rb(u0, h - 0.06, v0, u1, h, v1, R.wood, 0.02);
  for (const [a, b] of [[u0 + 0.04, v0 + 0.04], [u1 - 0.1, v0 + 0.04], [u0 + 0.04, v1 - 0.1], [u1 - 0.1, v1 - 0.1]]) rb(a, 0, b, a + 0.06, h - 0.06, b + 0.06, R.wood_dark);
  return h;
}
function chest(u, v, gold, broke) {                                  // the house's cash: one iron-bound chest, open; full at full_at, a stack of coin beside it for every stack_each over
  const R = VOX.props.room, C = R.chest, w = 0.56, d = 0.36, h = 0.3, f = broke ? 0 : Math.min(1, Math.max(0, gold) / C.full_at);
  rb(u - w / 2, 0, v - d / 2, u + w / 2, 0.04, v + d / 2, R.wood_dark);
  rb(u - w / 2, 0.04, v - d / 2, u - w / 2 + 0.05, h, v + d / 2, R.wood); rb(u + w / 2 - 0.05, 0.04, v - d / 2, u + w / 2, h, v + d / 2, R.wood);
  rb(u - w / 2, 0.04, v - d / 2, u + w / 2, h, v - d / 2 + 0.05, R.wood); rb(u - w / 2, 0.04, v + d / 2 - 0.05, u + w / 2, h, v + d / 2, R.wood);
  for (const a of [-w / 2, -0.03, w / 2 - 0.06]) rb(u + a - 0.01, 0.02, v + d / 2 - 0.02, u + a + 0.07, h + 0.01, v + d / 2 + 0.02, R.iron);   // the bands
  rb(u - 0.05, h * 0.55, v + d / 2 + 0.01, u + 0.05, h * 0.8, v + d / 2 + 0.04, R.iron);   // the lock
  rb(u - w / 2, h, v - d / 2 - 0.05, u + w / 2, h + 0.3, v - d / 2, R.wood); rb(u - w / 2, h + 0.26, v - d / 2 - 0.06, u + w / 2, h + 0.3, v - d / 2 + 0.01, R.iron);   // the lid, standing open
  if (f > 0) {
    const y = 0.04 + (h - 0.06) * f;
    rb(u - w / 2 + 0.05, 0.04, v - d / 2 + 0.05, u + w / 2 - 0.05, y, v + d / 2 - 0.05, R.silver, 0.02);
    for (let k = 0; k < 5; k++) { const a = ((hash('c' + k) % 9) - 4) * 0.05, b = ((hash('d' + k) % 5) - 2) * 0.05; rb(u + a - 0.04, y, v + b - 0.04, u + a + 0.04, y + 0.03, v + b + 0.04, R.silver_hi); }
  }
  const stacks = broke ? 0 : Math.min(C.stacks_max, Math.floor(Math.max(0, gold - C.full_at) / C.stack_each));
  for (let k = 0; k < stacks; k++) { const a = u + w / 2 + 0.14 + (k % 2) * 0.16, b = v - 0.12 + ((k / 2) | 0) * 0.18, hh = 0.1 + (hash('s' + k) % 3) * 0.04; rb(a - 0.06, 0, b - 0.06, a + 0.06, hh, b + 0.06, R.silver, 0.02); rb(a - 0.05, hh, b - 0.05, a + 0.05, hh + 0.01, b + 0.05, R.silver_hi); }
}
function places(r) {                                                  // [how many places at the work, how many filled]
  const P = VOX.props.room.places, n = Math.max(1, Math.min(P.max, Math.ceil((r.room_for || 0) / P.per)));
  return [n, r.workers > 0 ? Math.max(1, Math.min(n, Math.round(n * r.workers / Math.max(1, r.room_for)))) : 0];
}
function hand(kind, name, u, v, face, pose, head) {                   // a worker: a figure from the people's looks, turned to face (radians), posed; head: a named house's own accent
  const g = makePerson(kind, name, !!head), U = g.userData;
  g.position.set(RO + u, 0, RO + v); g.rotation.y = face;
  if (pose === 'work' || pose === 'sit') { U.shL.rotation.x = -1.1; U.shR.rotation.x = -1.1; }
  if (pose === 'carry') { U.shL.rotation.x = Math.PI; U.shR.rotation.x = Math.PI; }
  if (pose === 'kneel') { U.hipL.rotation.x = 1.15; U.hipR.rotation.x = 1.15; U.shL.rotation.x = -0.9; U.shR.rotation.x = -0.9; g.position.y = 0.4 * VOX.scale.person_height * (Math.cos(1.15) - 1) + 0.02; }   // on the knees, the shins back along the floor
  if (pose === 'sit') { U.hipL.rotation.x = -1.15; U.hipR.rotation.x = -1.15; g.position.y = VOX.props.room.scale.seat - 0.4 * VOX.scale.person_height; }   // on the stool, the shins sloping to the floor
  roomFigs.push(g);
  return g;
}
function seatsAt(r, list, kind, face, sit) {                         // the places: a stool at each, a hand at the first filled ones
  const [n, filled] = places(r);
  list.slice(0, n).forEach(([u, v, f], k) => {                      // a place may face its own way (third value)
    const fc = f == null ? face : f;
    if (k >= filled) stool(u, v);
    else if (sit) { stool(u, v); hand(kind, r.name + k, u, v, fc, 'sit'); }
    else hand(kind, r.name + k, u, v, fc, 'work');
  });
}
function sweepMill(r, L, W, kind) {                                  // the trapiche (upright rollers) or the flour mill (a flat runner on a bed stone; Daniel, 2026-12-21: by analogy), turned by a beast at a sweep walking a circle of trodden earth
  const R = VOX.props.room, cu = 2.6, cv = 2.6, rad = 2.0;
  for (let k = 0; k < 40; k++) { const a = k / 40 * Math.PI * 2, u = cu + Math.cos(a) * rad, v = cv + Math.sin(a) * rad; if (u > 0.2 && v > 0.2 && u < L - 0.1 && v < W - 0.1) rb(u - 0.2, 0, v - 0.2, u + 0.2, 0.015, v + 0.2, R.trodden); }
  let top;
  if (kind === 'trapiche') {
    rb(cu - 0.6, 0, cv - 0.3, cu + 0.6, 0.18, cv + 0.3, R.wood_dark);   // the bed
    for (const a of [-0.36, 0, 0.36]) { rb(cu + a - 0.11, 0.18, cv - 0.11, cu + a + 0.11, 0.7, cv + 0.11, R.roller, 0.03); rb(cu + a - 0.13, 0.22, cv - 0.13, cu + a + 0.13, 0.27, cv + 0.13, R.iron); rb(cu + a - 0.13, 0.6, cv - 0.13, cu + a + 0.13, 0.65, cv + 0.13, R.iron); }   // three upright rollers, iron-banded, to the person's chest
    rb(cu - 0.6, 0.7, cv - 0.25, cu + 0.6, 0.8, cv + 0.25, R.wood_dark); // the cap over the rollers (no gallows: studio QA S1)
    rb(cu - 0.05, 0.8, cv - 0.05, cu + 0.05, 0.92, cv + 0.05, R.wood);    // the middle roller's head, the sweep on it
    top = 0.9;
    rb(cu - 0.1, 0.18, cv - 0.45, cu + 0.1, 0.2, cv - 0.3, '#7fa34a');
    rb(4.2, 0, -0.1, 6.9, 0.95, 0.25, R.walls.brick, 0.03); rb(4.2, 0.95, -0.12, 6.9, 1.0, 0.27, darker(R.walls.brick, 0.15));   // the brick wall the furnace stands against, in the yard
    for (const [u, v] of [[3.95, 0.5], [3.95, 0.95], [6.95, 1.4]]) piece('molasses', u, v, 0, 0.36, 2);   // jars by it
    rb(4.4, 0, 0.3, 6.7, 0.36, 1.1, R.walls.brick, 0.03);                 // the pans over their furnace
    for (let k = 0; k < 3; k++) { const u = 4.55 + k * 0.72; rb(u, 0.36, 0.4, u + 0.55, 0.46, 0.95, R.clay); rb(u + 0.06, 0.41, 0.46, u + 0.49, 0.47, 0.89, '#5a3a1a'); rb(u + 0.15, 0.06, 1.08, u + 0.4, 0.22, 1.12, R.fire); }
    if (r.workers > 0) hand('liberto', r.name + 'feed', cu, cv + 0.75, Math.PI, 'work');
  } else {
    const disc = (r0, y0, y1, c) => { rb(cu - r0, y0, cv - r0 * 0.42, cu + r0, y1, cv + r0 * 0.42, c); rb(cu - r0 * 0.42, y0, cv - r0, cu + r0 * 0.42, y1, cv + r0, c); rb(cu - r0 * 0.72, y0, cv - r0 * 0.72, cu + r0 * 0.72, y1, cv + r0 * 0.72, c); };   // a ring of boxes that reads round
    disc(0.75, 0, 0.22, R.stone_dark);                                 // the plinth
    disc(0.62, 0.22, 0.36, '#c8c2b6');                                 // the bed stone
    disc(0.5, 0.36, 0.5, '#d8d2c6');                                   // the runner
    rb(cu - 0.06, 0.5, cv - 0.06, cu + 0.06, 0.95, cv + 0.06, R.wood); rb(cu - 0.18, 0.14, cv + 0.7, cu + 0.18, 0.22, cv + 0.95, R.wood_dark);   // the shaft; the flour's chute
    top = 0.88;
    if (r.workers > 0) hand('liberto', r.name + 'feed', cu - 0.9, cv + 0.6, Math.PI / 2, 'work');
  }
  rb(cu, top, cv - 0.06, cu + rad, top + 0.12, cv + 0.06, R.wood);    // the sweep
  const len = kind === 'trapiche' ? 1.0 : 0.85, back = len * 0.76, mule = kind !== 'trapiche';   // the beast's neck under the sweep's end (studio QA rooms, finding 3)
  rb(cu + rad - 0.04, back, cv - 0.04, cu + rad + 0.04, top, cv + 0.04, R.wood_dark);   // the drop
  rb(cu + rad - len * 0.26, back, cv - 0.05, cu + rad + len * 0.26, back + 0.06, cv + 0.05, R.wood_dark);   // the yoke across the neck
  beast(cu + rad, cv + len / 2, len, mule ? '#5a4636' : '#7a4a2e', -1, true, mule);
}
function mix(a, b, k) { return '#' + new THREE.Color(a).lerp(new THREE.Color(b), k).getHexString(); }
function disc(cu, cv, r0, y0, y1, c) { rb(cu - r0, y0, cv - r0 * 0.42, cu + r0, y1, cv + r0 * 0.42, c, 0.02); rb(cu - r0 * 0.42, y0, cv - r0, cu + r0 * 0.42, y1, cv + r0, c, 0.02); rb(cu - r0 * 0.72, y0, cv - r0 * 0.72, cu + r0 * 0.72, y1, cv + r0 * 0.72, c, 0.02); }   // a ring of boxes that reads round
function basket(u, v, col) { const W = VOX.props.room.trade.wicker; disc(u, v, 0.19, 0, 0.26, W); disc(u, v, 0.15, 0.26, 0.3, col); }   // round (studio QA trade rooms, 13)
function trough(u0, v0, u1, v1, y0, y1, fill) {                    // a trough: a floor and four sides, its fill showing inside (studio QA trade rooms, 4)
  const R = VOX.props.room, e = 0.06; rb(u0, y0, v0, u1, y0 + 0.05, v1, R.wood, 0.02);
  rb(u0, y0, v0, u1, y1, v0 + e, R.wood, 0.02); rb(u0, y0, v1 - e, u1, y1, v1, R.wood, 0.02); rb(u0, y0, v0, u0 + e, y1, v1, R.wood, 0.02); rb(u1 - e, y0, v0, u1, y1, v1, R.wood, 0.02);
  rb(u0 + e, y0 + 0.05, v0 + e, u1 - e, y1 - 0.07, v1 - e, fill);
}
function fish(u, v, y, col, split) { rb(u - 0.13, y, v - 0.05, u + 0.09, y + 0.04, v + 0.05, col); rb(u + 0.09, y, v - 0.07, u + 0.15, y + 0.03, v + 0.07, darker(col, 0.15)); if (split) rb(u - 0.12, y + 0.04, v - 0.01, u + 0.08, y + 0.045, v + 0.01, darker(col, 0.35)); }   // a fish lying: body, tail, the split's spine
function hung(u, v, y, col, flat) {                                // a fish hung by its tail from a rod at y: the tail fanned at the top, the body tapering to the head
  const t = flat ? 0.02 : 0.04, d = darker(col, 0.25);
  rb(u - 0.07, y - 0.08, v - t, u + 0.07, y, v + t, d); rb(u - 0.02, y - 0.12, v - t, u + 0.02, y - 0.08, v + t, d);
  rb(u - 0.06, y - 0.4, v - t, u + 0.06, y - 0.12, v + t, col); rb(u - 0.04, y - 0.5, v - t, u + 0.04, y - 0.4, v + t, d);
  if (flat) rb(u - 0.01, y - 0.4, v - t - 0.005, u + 0.01, y - 0.12, v + t + 0.005, d);
}
function jar(u, v, y, col) { rb(u - 0.09, y, v - 0.09, u + 0.09, y + 0.2, v + 0.09, col); rb(u - 0.06, y + 0.2, v - 0.06, u + 0.06, y + 0.25, v + 0.06, darker(col, 0.15)); }
function shelf(u0, u1, y) { const R = VOX.props.room; rb(u0, y, 0, u1, y + 0.04, 0.3, R.wood); for (const u of [u0 + 0.05, u1 - 0.1]) rb(u, y - 0.12, 0, u + 0.05, y, 0.05, R.wood_dark); }   // a shelf on the far wall
function barrel(u, v, top) { const R = VOX.props.room; rb(u - 0.2, 0, v - 0.2, u + 0.2, 0.5, v + 0.2, R.wood, 0.02); for (const y of [0.08, 0.4]) rb(u - 0.21, y, v - 0.21, u + 0.21, y + 0.05, v + 0.21, R.iron); rb(u - 0.16, 0.5, v - 0.16, u + 0.16, 0.54, v + 0.16, top); }
function heap(u, v, r0, col) { for (let k = 0; k < 4; k++) { const s = r0 * (1 - k * 0.24); rb(u - s, k * 0.14, v - s * 0.8, u + s, k * 0.14 + 0.14, v + s * 0.8, k % 2 ? darker(col, 0.06) : col, 0.04); } }
function crew(r, list, kind) {                                       // the works' places [u, v, face, pose]: a hand at each filled one, a stool where a hand is missing; the hands made
  const [n, filled] = places(r), out = [];
  const all = list.slice(0, n); while (all.length < n) { const [u, v, f, p] = list[list.length - 1]; all.push([u + 0.45 * (all.length - list.length + 1), v, f, p]); }   // more places than the list: beside its last
  all.forEach(([u, v, f, pose], k) => { if (k < filled) out.push(hand(kind, r.name + 'c' + k, u, v, f, pose)); else stool(u, v); });
  return out;
}
function kilnYard(r, L, W, tiles) {                                  // the ladrillar or tejar: moulds under a lean-to, the raw pieces drying in rows, a kiln open at the top, fired ones stacked (concept_rooms_works)
  const R = VOX.props.room, C = R.trade, br = R.walls.brick, made = r.makes || (tiles ? 'teja' : 'fired_brick');
  for (let u = 0.3; u < 3.2; u += 1.4) { rb(u, 0, 1.5, u + 0.1, 1.15, 1.6, R.wood_dark); rb(u, 0, -0.05, u + 0.1, 1.45, 0.05, R.wood_dark); }   // the posts, low in front, tall at the back
  rb(0.2, 1.39, -0.08, 3.3, 1.45, 0.08, R.wood_dark); rb(0.2, 1.09, 1.47, 3.3, 1.15, 1.63, R.wood_dark);   // the plates they carry
  for (let k = 0; k < 4; k++) rb(0.2, 1.39 - k * 0.08, -0.1 + k * 0.42, 3.3, 1.45 - k * 0.08, 0.36 + k * 0.42, k % 2 ? R.wood : darker(R.wood, 0.08));   // the lean-to's boards, falling to the front
  const h = table(0.5, 0.4, 2.6, 1.0, 0.36);
  for (let k = 0; k < 3; k++) { const u = 0.7 + k * 0.65; rb(u, h, 0.5, u + 0.45, h + 0.08, 0.56, R.wood); rb(u, h, 0.84, u + 0.45, h + 0.08, 0.9, R.wood); rb(u, h, 0.5, u + 0.06, h + 0.08, 0.9, R.wood); rb(u + 0.39, h, 0.5, u + 0.45, h + 0.08, 0.9, R.wood); rb(u + 0.06, h, 0.56, u + 0.39, h + 0.05, 0.84, C.raw_clay); }   // the moulds
  for (let i = 0; i < 4; i++) for (let j = 0; j < 7; j++) { const u = 1.9 + j * 0.26, v = 2.0 + i * 0.24; if (tiles) { rb(u - 0.1, 0, v - 0.07, u + 0.1, 0.05, v + 0.07, C.raw_clay); rb(u - 0.1, 0.05, v - 0.03, u + 0.1, 0.08, v + 0.03, darker(C.raw_clay, 0.1)); } else rb(u - 0.09, 0, v - 0.06, u + 0.09, 0.08, v + 0.06, C.raw_clay); }   // drying in rows, unfired
  for (const [a, b, c, d] of [[4.0, 0.3, 5.4, 0.45], [4.0, 1.55, 5.4, 1.7], [4.0, 0.45, 4.15, 1.55], [5.25, 0.45, 5.4, 1.55]]) rb(a, 0, b, c, 1.0, d, br, 0.03);   // the kiln, open at the top
  rb(4.15, 0, 0.45, 5.25, 0.7, 1.55, R.fire); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) rb(4.18 + i * 0.27, 0.7, 0.48 + j * 0.27, 4.4 + i * 0.27, 0.8, 0.7 + j * 0.27, darker(br, 0.2), 0.04);   // the ware stacked in it, the fire showing between
  rb(4.5, 0.05, 1.69, 4.9, 0.4, 1.72, C.dark); rb(4.55, 0.07, 1.7, 4.85, 0.28, 1.73, R.fire);
  for (let k = 0; k < 2; k++) { let y = 0; for (let j = 0; j < 4; j++) y += piece(made, 5.45 + k * 0.0, 2.05 + k * 0.5, y, 0.42, j) || 0.2; }
  crew(r, [[1.6, 1.3, Math.PI, 'work'], [3.0, 3.2, Math.PI, 'work']], 'liberto');
}
function foundry(r, L, W, bar) {                                     // the fundición or ferrería: a clay furnace, the bellows, a stone block with the crucible and the bars
  const R = VOX.props.room, C = R.trade;
  disc(4.4, 0.9, 0.5, 0, 0.6, R.clay); disc(4.4, 0.9, 0.36, 0.6, 1.0, R.clay); disc(4.4, 0.9, 0.2, 1.0, 1.2, darker(R.clay, 0.1));
  rb(4.3, 1.18, 0.8, 4.5, 1.22, 1.0, C.dark); rb(4.25, 0.1, 1.36, 4.55, 0.35, 1.42, C.dark); rb(4.3, 0.12, 1.38, 4.5, 0.28, 1.43, R.fire);
  rb(3.2, 0.12, 0.7, 3.85, 0.16, 1.1, R.wood); rb(3.2, 0.32, 0.7, 3.85, 0.36, 1.1, R.wood); rb(3.25, 0.16, 0.74, 3.8, 0.32, 1.06, C.leather); rb(3.85, 0.2, 0.86, 4.0, 0.26, 0.94, R.iron); rb(3.0, 0.32, 0.86, 3.2, 0.36, 0.94, R.wood);   // the bellows
  rb(1.9, 0, 1.0, 2.9, 0.38, 1.6, C.stone, 0.02);
  rb(2.0, 0.38, 1.1, 2.24, 0.54, 1.34, R.clay); rb(2.04, 0.5, 1.14, 2.2, 0.55, 1.3, bar === 'gold_bar' ? C.gold_melt : R.fire);   // the crucible
  for (let k = 0; k < 3; k++) piece(r.makes || bar, 2.45 + (k % 2) * 0.22, 1.2 + ((k / 2) | 0) * 0.22, 0.38, 0.28, k);
  crew(r, [[3.5, 1.45, Math.PI, 'work'], [2.4, 1.95, Math.PI, 'work']], 'liberto');
}
/* The Cabildo's chamber and the Governor's hall (?hall=cabildo|gobernador; concept_halls, approved with fixes 2026-12-21):
   the same cutaway room, its things counted from /api/spectate/hall/<which> (props.room.halls). */
function chair(u, v, face, o = {}) {                                 // a high-backed chair, its back behind the sitter who faces `face`; o.y0 lifts it (a dais), o.big makes the governor's
  const R = VOX.props.room, H = R.halls, y0 = o.y0 || 0, y = y0 + R.scale.seat, s = o.big ? 0.18 : 0.14, top = y0 + (o.big ? 1.15 : 0.85);
  const fu = Math.round(Math.sin(face)), fv = Math.round(Math.cos(face)), bu = u - fu * s, bv = v - fv * s;
  rb(u - s, y - 0.05, v - s, u + s, y, v + s, R.wood); rb(u - s + 0.02, y, v - s + 0.02, u + s - 0.02, y + 0.03, v + s - 0.02, H.cushion);
  for (const a of [-s + 0.01, s - 0.05]) for (const b of [-s + 0.01, s - 0.05]) rb(u + a, y0, v + b, u + a + 0.04, y - 0.05, v + b + 0.04, R.wood_dark);
  const across = (a0, ya, a1, yb, b0, b1, c) => fu ? rb(bu + b0 * fu, ya, v + a0, bu + b1 * fu, yb, v + a1, c) : rb(u + a0, ya, bv + b0 * fv, u + a1, yb, bv + b1 * fv, c);   // a board across the back: a along it, b toward the sitter
  across(-s, y, s, top, -0.03, 0.03, R.wood_dark);
  across(-s + 0.04, y + 0.1, s - 0.04, top - 0.08, 0.03, 0.04, H.cushion);   // the back's leather
  for (const a of [-s, s - 0.05]) across(a, top, a + 0.05, top + 0.07, -0.03, 0.03, R.wood);   // the finials
  if (o.big) for (const a of [-s, s - 0.04]) { const c0 = a, c1 = a + 0.04; fu ? rb(u - s, y + 0.18, v + c0, u + s, y + 0.22, v + c1, R.wood) : rb(u + c0, y + 0.18, v - s, u + c1, y + 0.22, v + s, R.wood); }   // its arms
}
function clothTable(u0, v0, u1, v1, y0, col) {                        // a table under a cloth that hangs a hand down its sides
  const R = VOX.props.room, h = y0 + R.scale.table;
  for (const [a, b] of [[u0 + 0.05, v0 + 0.05], [u1 - 0.11, v0 + 0.05], [u0 + 0.05, v1 - 0.11], [u1 - 0.11, v1 - 0.11]]) rb(a, y0, b, a + 0.06, h - 0.06, b + 0.06, R.wood_dark);
  rb(u0, h - 0.06, v0, u1, h, v1, R.wood);
  if (col) { rb(u0 - 0.04, h, v0 - 0.04, u1 + 0.04, h + 0.01, v1 + 0.04, col); rb(u0 - 0.04, h - 0.22, v1, u1 + 0.04, h, v1 + 0.04, col, 0.02); rb(u1, h - 0.22, v0 - 0.04, u1 + 0.04, h, v1 + 0.04, col, 0.02); rb(u0 - 0.04, h - 0.22, v0 - 0.04, u1 + 0.04, h, v0, col, 0.02); rb(u0 - 0.04, h - 0.22, v0 - 0.04, u0, h, v1 + 0.04, col, 0.02); }
  return h + (col ? 0.01 : 0);
}
function bench(u0, v0, u1, v1) { const R = VOX.props.room, y = R.scale.seat; rb(u0, y - 0.05, v0, u1, y, v1, R.wood, 0.02); const along = u1 - u0 > v1 - v0; for (const t of [0.04, along ? (u1 - u0) - 0.1 : (v1 - v0) - 0.1]) along ? rb(u0 + t, 0, v0 + 0.03, u0 + t + 0.06, y - 0.05, v1 - 0.03, R.wood_dark) : rb(u0 + 0.03, 0, v0 + t, u1 - 0.03, y - 0.05, v0 + t + 0.06, R.wood_dark); }
function papers(u, v, y, n, salt) { const H = VOX.props.room.halls; for (let k = 0; k < n; k++) { const a = u + (k % 3) * 0.22 + ((hash(salt + k) % 3) - 1) * 0.02, b = v + ((k / 3) | 0) * 0.24; rb(a, y, b, a + 0.16, y + 0.008 + k * 0.001, b + 0.2, H.paper); rb(a + 0.03, y + 0.009 + k * 0.001, b + 0.04, a + 0.13, y + 0.012 + k * 0.001, b + 0.05, H.ink); } }
function book(u, v, y) { const H = VOX.props.room.halls; rb(u, y, v, u + 0.17, y + 0.03, v + 0.24, H.paper); rb(u + 0.19, y, v, u + 0.36, y + 0.03, v + 0.24, H.paper); rb(u + 0.165, y, v - 0.01, u + 0.195, y + 0.035, v + 0.25, '#5a3a22'); rb(u + 0.03, y + 0.031, v + 0.04, u + 0.14, y + 0.034, v + 0.2, '#b8ae98'); rb(u + 0.22, y + 0.031, v + 0.04, u + 0.33, y + 0.034, v + 0.2, '#b8ae98'); }
function arca(u, v, locks) {                                         // the town's chest, closed, with a lock for each key-holder
  const R = VOX.props.room, H = R.halls;
  rb(u - 0.34, 0, v - 0.2, u + 0.34, 0.36, v + 0.2, R.wood, 0.02); rb(u - 0.36, 0.36, v - 0.22, u + 0.36, 0.46, v + 0.22, R.wood_dark);
  for (const a of [-0.3, -0.11, 0.06, 0.26]) rb(u + a, 0, v - 0.21, u + a + 0.05, 0.47, v + 0.23, R.iron);   // the bands, clear of the locks (studio QA halls, 7)
  for (let k = 0; k < locks; k++) { const a = -0.17 + k * 0.17; rb(u + a - 0.04, 0.16, v + 0.2, u + a + 0.04, 0.28, v + 0.235, H.brass); rb(u + a - 0.01, 0.18, v + 0.235, u + a + 0.01, 0.23, v + 0.24, R.iron); }
}
function seated(kind, name, u, v, face, dy) { const g = hand(kind, name, u, v, face, 'sit', true); g.position.y += dy || 0; return g; }
function halberd(g) {                                                // the pike made a halberd: an axe blade and a back spike under its point (the concept's guards)
  const h = VOX.scale.person_height, H = VOX.props.room.halls, U = g.userData;
  const b = part(0.02 * h, 0.14 * h, 0.13 * h, H.halberd, 1.4 * h); b.position.z = 0.13 * h; U.shL.add(b);
  const s = part(0.02 * h, 0.03 * h, 0.08 * h, H.halberd, 1.33 * h); s.position.z = 0.005 * h; U.shL.add(s);
}
function twist(u, y, v) {                                            // a roll of tobacco twisted like rope, dark, tied at both ends (Daniel's fix: not sticks)
  const W2 = VOX.props.room.works;
  for (let k = 0; k < 5; k++) rb(u + k * 0.06, y, v - 0.035 + (k % 2) * 0.014, u + k * 0.06 + 0.065, y + 0.055 + (k % 2) * 0.01, v + 0.035 + (k % 2) * 0.014, k % 2 ? W2.twist_hi : W2.twist);
  for (const a of [0.02, 0.26]) rb(u + a, y, v - 0.045, u + a + 0.02, y + 0.07, v + 0.055, W2.cord);
}
function crate(u0, v0, u1, v1, hh) {                                 // an open crate: a floor and four sides, what is in it showing
  const R = VOX.props.room, e = 0.04;
  rb(u0, 0, v0, u1, 0.04, v1, R.wood, 0.02);
  rb(u0, 0, v0, u1, hh, v0 + e, R.wood, 0.02); rb(u0, 0, v1 - e, u1, hh, v1, R.wood, 0.02); rb(u0, 0, v0, u0 + e, hh, v1, R.wood, 0.02); rb(u1 - e, 0, v0, u1, hh, v1, R.wood, 0.02);
  rb(u0, hh * 0.45, v1, u1, hh * 0.55, v1 + 0.01, R.wood_dark);
}
function rack(r, u0, u1) {                                           // the smith's rack against the far wall: hoes and machetes hung, one for every rack_each of tools held (Daniel's fix)
  const R = VOX.props.room, W2 = R.works, held = (ROOM.goodsByRoom[roomB] || []).filter(g => g.good === r.makes).reduce((t, g) => t + g.qty, 0);
  rb(u0, 1.0, 0, u1, 1.1, 0.04, R.wood_dark);                       // a board on the wall, a peg for each tool (studio QA four works, 2)
  const n = Math.min(W2.rack_most, Math.ceil(held / W2.rack_each)); r.shelved = r.makes;   // the tools held are on the wall, not in a crate as well
  for (let k = 0; k < n; k++) {
    const u = u0 + 0.12 + k * (u1 - u0 - 0.26) / Math.max(1, W2.rack_most - 1);
    rb(u, 1.03, 0.04, u + 0.03, 1.06, 0.1, R.wood);
    if (k % 2) { rb(u, 0.28, 0.05, u + 0.035, 1.03, 0.085, R.wood); rb(u - 0.075, 1.0, 0.04, u + 0.11, 1.2, 0.06, R.iron); }   // a hoe hung blade-up, its broad blade to the room
    else { rb(u - 0.01, 0.5, 0.04, u + 0.07, 0.92, 0.055, W2.steel); rb(u - 0.015, 0.84, 0.04, u + 0.075, 0.92, 0.058, W2.steel); rb(u + 0.005, 0.92, 0.04, u + 0.055, 1.08, 0.07, W2.grip); }   // a machete: a broad blade, a dark grip on the peg
  }
}
function albarelo(u, y, v, salt) {                                   // an apothecary's jar, white with a blue band, waisted
  const W2 = VOX.props.room.works, s = 0.07 + (salt % 3) * 0.01;
  rb(u - s, y, v - s, u + s, y + 0.07, v + s, W2.albarelo); rb(u - s * 0.82, y + 0.07, v - s * 0.82, u + s * 0.82, y + 0.13, v + s * 0.82, W2.albarelo_band); rb(u - s, y + 0.13, v - s, u + s, y + 0.2, v + s, W2.albarelo);   // waisted, the band at the waist
  rb(u - s * 0.7, y + 0.2, v - s * 0.7, u + s * 0.7, y + 0.24, v + s * 0.7, W2.albarelo); rb(u - s * 0.8, y + 0.24, v - s * 0.8, u + s * 0.8, y + 0.26, v + s * 0.8, W2.albarelo_band);
}
function vat(u, v, r0, hh) {                                          // a dyer's vat: staves, two hoops, the indigo in it
  const R = VOX.props.room, W2 = R.works;
  disc(u, v, r0, 0, 0.06, R.wood);                                    // hollow, the dye seen inside it (studio QA four works, 1; as the trough)
  const ring = (rr, y0, y1, c, w) => { for (let k = 0; k < 16; k++) { const a = k / 16 * Math.PI * 2, cu = u + Math.cos(a) * rr, cv = v + Math.sin(a) * rr; rb(cu - w, y0, cv - w, cu + w, y1, cv + w, c); } };
  ring(r0 - 0.04, 0.06, hh, R.wood, 0.05);                            // the staves
  for (const y of [0.1, hh - 0.14]) ring(r0 - 0.02, y, y + 0.05, R.iron, 0.04);   // the hoops
  disc(u, v, r0 - 0.07, 0.06, hh - 0.1, W2.indigo);                   // the dye, a hand below the rim
}
const ROOMS = {                                                       // the works' own things, by type:chain (the rest stand at a plain work table)
  'hall:cabildo'(r, L, W) {                                           // the sala capitular: the long table under its cloth, the alcaldes at its ends, the regidores along it, the clerk, the town's chest, the bench, the board of tasas
    const R = VOX.props.room, H = R.halls, d = ROOM.hall, K = d.kinds || {};
    rb(2.96, 1.15, 0, 3.04, 1.85, 0.05, R.wood_dark); rb(2.76, 1.53, 0, 3.24, 1.61, 0.05, R.wood_dark);   // the cross on the wall
    const h = clothTable(1.7, 1.5, 4.3, 2.3, 0, H.cloth);
    rb(2.97, h, 1.87, 3.03, h + 0.03, 1.93, H.brass); rb(2.985, h + 0.03, 1.885, 3.015, h + 0.15, 1.915, H.candle); rb(2.99, h + 0.15, 1.89, 3.01, h + 0.18, 1.91, R.fire);   // the candle
    papers(2.0, 1.65, h, Math.min(H.papers_most, d.motions || 0), 'mo');   // a paper for each motion
    if ((d.last_result || []).length) { disc(3.9, 1.9, 0.1, h, h + 0.2, H.jar); disc(3.9, 1.9, 0.06, h + 0.2, h + 0.25, darker(H.jar, 0.15)); for (const [a, b] of [[-0.03, 0], [0.02, 0.03], [0.01, -0.03]]) rb(3.9 + a - 0.015, h + 0.25, 1.9 + b - 0.015, 3.9 + a + 0.015, h + 0.27, 1.9 + b + 0.015, '#3a2a1e'); }   // the jar the votes were cast in, beans at its mouth
    const al = (d.seats || []).filter(s => s.office === 'alcalde'), rg = (d.seats || []).filter(s => s.office !== 'alcalde');
    const alPlaces = [[1.4, 1.9, Math.PI / 2], [4.6, 1.9, -Math.PI / 2]].slice(0, H.chairs.alcalde);
    const rgPlaces = [[2.2, 1.2, 0], [3.0, 1.2, 0], [3.8, 1.2, 0], [2.2, 2.6, Math.PI], [3.0, 2.6, Math.PI], [3.8, 2.6, Math.PI]].slice(0, H.chairs.regidor);
    for (const [list, who] of [[alPlaces, al], [rgPlaces, rg]]) list.forEach(([u, v, f], k) => { chair(u, v, f); if (who[k]) seated(K[who[k].house] || 'mercader', who[k].house, u, v, f); });
    const ch = table(0.6, 2.7, 1.3, 3.3); book(0.75, 2.88, ch); rb(1.15, ch, 2.78, 1.23, ch + 0.07, 2.86, H.ink); rb(1.18, ch + 0.07, 2.81, 1.195, ch + 0.22, 2.825, H.candle);   // the clerk's desk: the book, the inkwell and quill
    chair(0.32, 3.0, Math.PI / 2); seated(H.clerk, 'escribano del cabildo', 0.32, 3.0, Math.PI / 2);   // his back to the wall, his front to the room (studio QA halls, 5)
    arca(5.3, 0.45, 3);                                                // the chest of three keys
    bench(0.12, 0.3, 0.45, 2.1); (d.candidates || []).slice(0, H.bench_most).forEach((c, k) => seated(K[c] || 'mercader', c, 0.36, 0.55 + k * 0.45, Math.PI / 2));   // the candidates wait on the bench
    rb(0, 1.25, 0.45, 0.03, 1.7, 1.95, R.wood_dark); rb(0, 1.28, 0.48, 0.045, 1.67, 1.92, R.wood);   // the board of tasas in its frame, a notice for each
    (d.tasas || []).slice(0, H.tasas_most).forEach((t, k) => { const v = 0.55 + k * 0.27; rb(0.045, 1.33, v, 0.06, 1.62, v + 0.2, H.paper); rb(0.06, 1.36, v + 0.08, 0.07, 1.42, v + 0.12, H.wax); });
  },
  'hall:gobernador'(r, L, W) {                                        // the sala de audiencias: the dais, the chair under its canopy, the table with papers and seal, the Cross of Burgundy, the guards, the strongbox, the petitioners
    const R = VOX.props.room, H = R.halls, C = VOX.props.civic, d = ROOM.hall, dy = 0.18;
    rb(0.15, 0, 0.15, 3.0, dy, 2.15, R.wood, 0.02); rb(0.15, 0, 2.15, 3.0, dy / 2, 2.4, R.wood_dark); rb(3.0, 0, 0.15, 3.25, dy / 2, 2.4, R.wood_dark);   // the dais and its step
    rb(0.75, dy, 0, 1.85, 1.95, 0.04, H.canopy_back, 0.02);           // the canopy: its back cloth in crimson, off the whitewash (studio QA halls, 1)
    rb(0.7, 1.93, 0, 1.9, 1.97, 0.97, H.canopy); rb(0.7, 1.76, 0.93, 1.9, 1.97, 0.97, H.canopy, 0.02); rb(1.86, 1.76, 0, 1.9, 1.97, 0.95, H.canopy, 0.02);   // the tester, thin, its valances
    rb(0.69, 1.72, 0.93, 1.91, 1.77, 0.98, H.brass); rb(1.87, 1.72, 0, 1.91, 1.77, 0.96, H.brass);   // the gold fringe
    for (const u of [0.7, 1.79]) { rb(u, dy, 0.8, u + 0.11, 1.76, 0.95, H.canopy_dark, 0.03); rb(u - 0.01, 0.9, 0.79, u + 0.12, 0.96, 0.96, H.brass); }   // the drapes, falling to the dais at its front corners, tied back
    chair(1.3, 0.6, 0, { y0: dy, big: true });
    if (d.governor) seated('gobernador', d.governor, 1.3, 0.6, 0, dy);
    const h = clothTable(0.75, 1.02, 1.85, 1.5, dy, null);
    papers(0.8, 1.06, h, Math.min(H.papers_most, d.petitions || 0), 'pe'); book(1.4, 1.18, h);   // a paper for each petition; the book of tariffs
    rb(1.78, h, 1.08, 1.84, h + 0.03, 1.14, H.wax); rb(1.79, h + 0.03, 1.09, 1.83, h + 0.11, 1.13, H.brass);   // the seal
    rb(3.42, 0, 0.22, 3.5, 2.1, 0.3, R.wood_dark); rb(3.41, 2.1, 0.21, 3.51, 2.16, 0.31, H.brass);   // the banner's pole
    rb(3.5, 1.97, 0.24, 4.36, 2.01, 0.28, R.wood_dark); rb(3.52, 1.17, 0.25, 4.3, 1.97, 0.27, C.flag);   // the Cross of Burgundy, ragged, on white
    for (let i = 0; i < 8; i++) { const a = 3.56 + i * 0.087, s = 0.095; rb(a, 1.9 - i * 0.09 - s, 0.27, a + s, 1.9 - i * 0.09, 0.285, C.flag_cross); rb(a, 1.24 + i * 0.09, 0.27, a + s, 1.24 + i * 0.09 + s, 0.285, C.flag_cross); if (i % 3 === 1) { rb(a + 0.02, 1.9 - i * 0.09 + 0.0, 0.27, a + 0.06, 1.9 - i * 0.09 + 0.04, 0.285, C.flag_cross); rb(a + 0.02, 1.24 + i * 0.09 - 0.04, 0.27, a + 0.06, 1.24 + i * 0.09, 0.285, C.flag_cross); } }
    const guards = ((d.budget || []).find(b => b.line === 'guardias') || {}).spend > 0 ? 2 : 1;
    halberd(hand('soldado', 'guardia del palacio 1', 3.8, 0.85, 0));
    if (guards > 1) halberd(hand('soldado', 'guardia del palacio 2', 0.45, 2.75, Math.PI / 2));
    chest(4.9, 0.5, d.treasury, d.treasury <= 0);                      // the royal treasury, in the strongbox
    bench(0.55, 3.05, 2.85, 3.35); for (let k = 0; k < Math.min(H.bench_most, d.petitions || 0); k++) seated(H.petitioners[k % H.petitioners.length], 'peticionario ' + k, 0.85 + k * 0.55, 3.2, Math.PI);   // before the dais, in the governor's sight (studio QA halls, 2)
  },
  'mill:textiles'(r) {                                                // the telar: looms along the back wall, a stool at each
    const R = VOX.props.room, m = Math.min(3, places(r)[0]), list = [];
    for (let k = 0; k < m; k++) {
      const u = 0.5 + k * 1.7, v = 0.35;
      for (const [a, b] of [[0, 0], [1.1, 0], [0, 0.95], [1.1, 0.95]]) rb(u + a, 0, v + b, u + a + 0.08, b ? 0.48 : 0.88, v + b + 0.08, R.wood);   // the back posts tall, the front at the lap
      rb(u, 0.8, v, u + 1.18, 0.88, v + 0.08, R.wood_dark);              // the cross-piece the heddles hang from
      for (const a of [0, 1.1]) rb(u + a, 0.8, v, u + a + 0.08, 0.86, v + 0.6, R.wood_dark);   // its arms forward
      rb(u, 0.4, v, u + 1.18, 0.48, v + 0.1, R.wood_dark);               // the back (warp) beam
      rb(u, 0.38, v + 0.95, u + 1.18, 0.48, v + 1.03, R.wood_dark);      // the breast beam at the weaver's lap
      for (let t = 0; t < 10; t++) { const a = u + 0.12 + t * 0.095; rb(a, 0.46, v + 0.1, a + 0.035, 0.48, v + 0.62, '#f1ede2'); }   // the warp, in threads
      rb(u + 0.1, 0.45, v + 0.62, u + 1.08, 0.48, v + 0.97, goodLook('cloth').col);   // the woven cloth, to the breast beam
      for (const y of [0.3, 0.74]) rb(u + 0.08, y, v + 0.36, u + 1.1, y + 0.05, v + 0.4, R.wood_dark); for (const a of [0.08, 1.06]) rb(u + a, 0.3, v + 0.36, u + a + 0.04, 0.8, v + 0.4, R.wood_dark);   // the heddle frame, upright and open
      for (let t = 0; t < 10; t++) rb(u + 0.13 + t * 0.095, 0.35, v + 0.37, u + 0.145 + t * 0.095, 0.74, v + 0.39, '#d8d0c0');   // its heddles, a thread each
      rb(u + 0.04, 0.8, v + 0.37, u + 0.08, 0.88, v + 0.39, '#d8d0c0'); rb(u + 1.1, 0.8, v + 0.37, u + 1.14, 0.88, v + 0.39, '#d8d0c0');   // the cords it hangs by
      for (const y of [0.42, 0.78]) rb(u + 0.08, y, v + 0.56, u + 1.1, y + 0.04, v + 0.6, R.wood); for (const a of [0.08, 1.06]) rb(u + a, 0.42, v + 0.56, u + a + 0.04, 0.86, v + 0.6, R.wood);   // the beater, an open frame hanging
      rb(u + 0.3, 0.04, v + 0.45, u + 0.9, 0.08, v + 0.6, R.wood_dark); // the treadles
      list.push([u + 0.6, v + 1.3]);
    }
    seatsAt({ ...r, room_for: Math.min(r.room_for, m * R.places.per) }, list, 'artesano', Math.PI, true);
  },
  'workshop:textiles'(r) {                                            // the sastrería: a long cutting table, shears, cloth; shelves of folded cloth; no hangers (studio QA S4)
    const R = VOX.props.room, h = table(0.9, 1.0, 3.5, 1.9);
    rb(1.1, h, 1.15, 2.6, h + 0.03, 1.75, goodLook('cloth').col); rb(2.8, h, 1.3, 3.1, h + 0.03, 1.36, R.iron); rb(2.8, h, 1.42, 3.1, h + 0.03, 1.48, R.iron);
    const held = (ROOM.goodsByRoom[roomB] || []).filter(g => g.good === r.makes).reduce((t, g) => t + g.qty, 0), L = goodLook(r.makes || 'clothing');
    let stacks = Math.min(12, Math.ceil(held / L.per)); r.shelved = r.makes;   // the shelves show the clothing held (studio QA rooms, 12), not a lot as well
    for (let k = 0; k < 3; k++) { const y = 0.25 + k * 0.28; rb(3.9, y, 0.3, 5.7, y + 0.04, 0.7, R.wood); for (let j = 0; j < 4 && stacks > 0; j++, stacks--) rb(4.0 + j * 0.42, y + 0.04, 0.35, 4.3 + j * 0.42, y + 0.16, 0.65, j % 2 ? '#7a4a3a' : '#3f5f7f'); }
    rb(3.85, 0, 0.3, 3.9, 1.05, 0.7, R.wood_dark); rb(5.7, 0, 0.3, 5.75, 1.05, 0.7, R.wood_dark);
    seatsAt(r, [[1.4, 2.25], [2.4, 2.25], [3.2, 2.25], [1.4, 0.65, 0], [2.4, 0.65, 0]], 'artesano', Math.PI, true);
  },
  'workshop:spirits'(r) {                                             // the alambique: a copper pot still on a brick fire, its arm into the cooling tub, a spout at the tub's foot (studio QA S8)
    const R = VOX.props.room;
    rb(0.5, 0, 0.5, 1.8, 0.6, 1.8, R.walls.brick, 0.03); rb(0.9, 0.08, 1.78, 1.4, 0.4, 1.82, '#2a1a12'); rb(1.0, 0.1, 1.8, 1.3, 0.3, 1.84, R.fire);
    rb(0.65, 0.6, 0.65, 1.65, 1.1, 1.65, R.copper, 0.02); rb(0.8, 1.1, 0.8, 1.5, 1.35, 1.5, R.copper); rb(1.0, 1.35, 1.0, 1.3, 1.6, 1.3, darker(R.copper, 0.1));
    rb(1.3, 1.45, 1.1, 2.63, 1.53, 1.2, R.copper);                     // the arm, down into the tub
    rb(2.55, 0.9, 1.1, 2.63, 1.53, 1.2, R.copper);
    rb(2.2, 0, 0.7, 3.0, 0.9, 1.6, R.wood, 0.02); rb(2.18, 0.2, 0.68, 3.02, 0.26, 1.62, R.iron); rb(2.18, 0.62, 0.68, 3.02, 0.68, 1.62, R.iron); rb(2.3, 0.86, 0.8, 2.9, 0.9, 1.5, '#5a7a8a');
    rb(2.55, 0.15, 1.6, 2.63, 0.23, 1.85, R.copper); piece('rum', 2.59, 2.05, 0, 0.42, 1);   // the spout, a cask under it
    seatsAt(r, [[1.15, 2.3], [3.4, 1.2], [0.4, 2.4]], 'liberto', Math.PI, false);
  },
  'mill:spirits'(r, L, W) { sweepMill(r, L, W, 'trapiche'); },
  'mill:grain'(r, L, W) { sweepMill(r, L, W, 'stones'); },
  bodega(r, L, W) {                                                   // bays fenced by timber sills, each owner's goods under its colour, a bay at least left empty (studio QA S2); the clerk's desk; porters
    const R = VOX.props.room, owners = (ROOM.ownLot ? [{ name: ROOM.name, goods: ROOM.ownLot, own: true }] : []).concat(r.tenants || []);
    let nb = Math.max(R.bays, owners.length + 1);
    const cap = Math.max(1, r.capacity || 1), qty = o => (o.goods || []).slice(0, 2).reduce((t, g) => t + g.qty, 0);
    const want = owners.map(o => o.own ? 1 : Math.max(1, Math.ceil(qty(o) / (cap / nb) - 0.25)));   // a tenant takes the bays its goods fill (studio QA rooms, finding 4)
    nb = Math.max(nb, want.reduce((t, n) => t + n, 0) + 1);
    const bw = (L - 0.6) / nb, depth = 2.4, bayCap = cap / nb, rowsAll = Math.floor((depth - 0.2) / 0.42), layers = R.lots.bay_layers;
    for (let k = 0; k <= nb; k++) rb(0.3 + k * bw - 0.05, 0, 0.3, 0.3 + k * bw + 0.05, 0.14, 0.3 + depth, R.wood_dark);
    rb(0.3, 0, 0.3 + depth - 0.05, 0.3 + nb * bw, 0.14, 0.3 + depth + 0.05, R.wood_dark);
    let at = 0;
    owners.forEach((o, k) => {
      const col = ownerCol(o.name, o.own ? 0 : k + 1), span = want[k] * bw, cols = Math.max(1, Math.floor((span - 0.3) / 0.42)), gs = (o.goods || []).slice(0, 2), tot = Math.max(1, qty(o));
      let v = 0.45;
      gs.forEach(g => {
        const rows = gs.length > 1 ? Math.max(1, Math.round(rowsAll * g.qty / tot)) : rowsAll, most = cols * rows * layers;
        lot(g.good, g.qty, 0.3 + at * bw + 0.12, v, cols, rows, o.own ? null : bayCap * want[k] * rows / rowsAll, col, o.own ? null : most);
        v += rows * 0.42 + 0.1;
      });
      at += want[k];
    });
    const h = table(L - 2.2, W - 1.6, L - 1.2, W - 1.05);
    rb(L - 2.0, h, W - 1.5, L - 1.6, h + 0.03, W - 1.25, '#efe6d0'); rb(L - 1.5, h, W - 1.45, L - 1.42, h + 0.1, W - 1.37, '#2a211a');   // the ledger, the ink
    stool(L - 1.7, W - 0.7); if (r.clerks) hand('vecino', r.name + 'clerk', L - 1.7, W - 0.7, Math.PI, 'sit');   // the clerk seated at it, as in the concept
    const porters = Math.min(3, Math.ceil((r.dock_workers || 0) / 6));
    for (let k = 0; k < porters; k++) { const u = 1.0 + k * 1.3, v = depth + 1.1; hand('cargador', r.name + 'p' + k, u, v, -Math.PI / 2 + k, 'carry'); piece(k % 2 ? 'grain' : 'raw_cotton', u, v, VOX.scale.person_height * 1.02, 0.42, k); }
  },
  farm(r, L, W) {                                                     // the farm's storeroom under thatch, tools on the wall; the crop's field outside its door (Daniel, 2026-12-21: not inside)
    const R = VOX.props.room, F = R.fields[r.chain] || R.fields.default, ft = R.floor_t;
    for (let k = 0; k < 4; k++) { const v = 0.7 + k * 0.55; rb(0.01, 0.08, v, 0.06, 1.0, v + 0.05, R.wood); rb(0.0, k % 2 ? 0.88 : 0.04, v - 0.08, 0.08, k % 2 ? 1.02 : 0.2, v + 0.13, R.iron); rb(0.0, 1.0, v, 0.1, 1.04, v + 0.05, R.wood_dark); }   // tools on pegs against the wall
    const d0 = W * 0.35;
    const dh = R.scale.door, wl = R.walls[roomKind(r).wall] || R.walls.plaster;
    rb(L - 0.05, 0, d0 - 0.08, L + 0.05, dh, d0, R.wood_dark); rb(L - 0.05, 0, d0 + 0.6, L + 0.05, dh, d0 + 0.68, R.wood_dark); rb(L - 0.05, dh, d0 - 0.08, L + 0.05, dh + 0.08, d0 + 0.68, R.wood_dark);   // the door out, to the person
    rb(L - 0.1, 0, 0, L + 0.05, 0.3, d0 - 0.08, wl, 0.02); rb(L - 0.1, 0, d0 + 0.68, L + 0.05, 0.3, W, wl, 0.02);   // the near wall cut low, so the room shows over it
    const rows = Math.max(3, Math.min(8, Math.round((r.fields || 8) / 3))), u0 = L + 0.6, y = -ft + 0.04;
    rb(u0 - 0.2, -ft, -0.2, u0 + rows * 0.5, y, W + 0.2, '#6a4a2e');
    for (let k = 0; k < rows; k++) for (let v = 0.1; v < W - 0.1; v += 0.4) {
      const u = u0 + k * 0.5 + 0.1, hh = F.h * (0.8 + (hash(k + ':' + v) % 5) * 0.06);
      rb(u - 0.04, y, v - 0.04, u + 0.04, y + hh * 0.6, v + 0.04, darker(F.crop, 0.2)); rb(u - 0.13, y + hh * 0.45, v - 0.13, u + 0.13, y + hh, v + 0.13, F.crop, 0.03);
      if (F.fruit) for (const [a, b] of [[-0.1, 0.06], [0.08, -0.08]]) rb(u + a - 0.04, y + hh * 0.8, v + b - 0.04, u + a + 0.04, y + hh + 0.04, v + b + 0.04, F.fruit);
    }
    const [n, filled] = places(r);
    for (let k = 0; k < filled; k++) hand('campesino', r.name + 'f' + k, u0 + 0.35 + (k % rows) * 0.5, 0.6 + ((k * 1.7) % (W - 1.2)), Math.PI / 2, 'work');
    for (let k = filled; k < n; k++) { const u = u0 + 0.35 + (k % rows) * 0.5, v = W - 0.4; rb(u - 0.02, -ft, v - 0.02, u + 0.02, 0.9, v + 0.02, R.wood); rb(u - 0.08, -ft, v - 0.02, u + 0.08, -0.05, v + 0.02, R.iron); }   // a hoe left standing for each hand missing
  },
  /* The food and works rooms (concept_rooms_food, concept_rooms_works; Daniel, 2026-12-21: "build the food and works
     rooms"). Colours of their own things in props.room.trade. Each keeps clear of the lots by the near edge, the chest
     and the made-bench (buildRoom). */
  'mill:tobacco'(r, L, W) {                                           // the secadero: leaves hanging in rows from the poles, green at the first rack to brown at the last; a worker tying
    const R = VOX.props.room, C = R.trade;
    [0.55, 1.35, 2.15].forEach((v, i) => {
      for (const u of [0.3, L - 0.45]) rb(u, 0, v - 0.05, u + 0.1, 1.75, v + 0.05, R.wood_dark);
      [1.65, 1.05].forEach((y, j) => {
        rb(0.3, y, v - 0.04, L - 0.35, y + 0.06, v + 0.04, R.wood);
        const k0 = (i * 2 + j) / 5;
        for (let u = 0.55; u < L - 0.6; u += 0.22) {
          const k = Math.min(1, k0 + (hash(u.toFixed(2) + ':' + i + j) % 5) * 0.04), col = k < 0.5 ? mix(C.leaf_green, C.leaf_yellow, k * 2) : mix(C.leaf_yellow, C.leaf_brown, k * 2 - 1);
          rb(u - 0.04, y - 0.4, v - 0.025, u + 0.04, y, v + 0.025, col); rb(u - 0.07, y - 0.32, v - 0.02, u + 0.07, y - 0.1, v + 0.02, col);
        }
      });
    });
    crew(r, [[2.6, 2.55, Math.PI, 'carry'], [4.0, 2.55, Math.PI, 'carry'], [1.4, 2.55, Math.PI, 'carry']], 'liberto');
  },
  'mill:cacao'(r, L, W) {                                             // the molino de cacao: a kneeling grinder at a stone metate with its roller, baskets of beans, a brazier, cakes of paste on a board
    const R = VOX.props.room, C = R.trade;
    for (const [u, v] of [[1.75, 1.0], [2.6, 1.0], [2.2, 1.4]]) rb(u, 0, v, u + 0.1, 0.2, v + 0.08, C.stone);
    rb(1.7, 0.18, 0.95, 2.75, 0.28, 1.5, C.stone, 0.02); rb(1.7, 0.28, 0.95, 1.95, 0.33, 1.5, C.stone);   // the metate, its raised back
    rb(2.0, 0.28, 1.02, 2.6, 0.3, 1.42, C.paste); rb(2.25, 0.3, 0.98, 2.35, 0.39, 1.46, C.stone_light);   // the paste, the roller
    for (let k = 0; k < 3; k++) basket(3.4 + k * 0.55, 0.4, k === 2 ? C.beans_dark : C.beans);
    rb(5.0, 0, 1.1, 5.05, 0.3, 1.15, R.iron); rb(5.4, 0, 1.1, 5.45, 0.3, 1.15, R.iron); rb(5.2, 0, 1.5, 5.25, 0.3, 1.55, R.iron);
    rb(4.95, 0.3, 1.05, 5.5, 0.4, 1.6, R.iron); rb(5.02, 0.4, 1.12, 5.43, 0.43, 1.53, R.fire);   // the brazier
    rb(3.5, 0, 1.75, 4.9, 0.04, 2.3, R.wood);                           // the board of cakes
    for (let k = 0; k < 6; k++) { const u = 3.75 + (k % 3) * 0.45, v = 1.88 + ((k / 3) | 0) * 0.28; rb(u - 0.15, 0.04, v - 0.08, u + 0.15, 0.1, v + 0.08, C.paste); rb(u - 0.08, 0.04, v - 0.12, u + 0.08, 0.1, v + 0.12, C.paste); }
    crew(r, [[2.25, 0.55, 0, 'kneel'], [4.2, 2.65, Math.PI, 'work']], 'mujer_ocre');
  },
  'workshop:cacao'(r, L, W) {                                         // the confitería: a copper pan on a brick stove, moulds on the work table, shelves of jars and tablets, sugar jars on a side table
    const R = VOX.props.room, C = R.trade, br = R.walls.brick;
    rb(3.4, 0, 0.25, 4.6, 0.55, 1.15, br, 0.03); rb(3.85, 0.08, 1.14, 4.15, 0.32, 1.17, C.dark); rb(3.9, 0.1, 1.15, 4.1, 0.26, 1.18, R.fire);
    disc(4.0, 0.7, 0.36, 0.55, 0.7, C.copper_pan); disc(4.0, 0.7, 0.28, 0.62, 0.71, C.paste); rb(4.36, 0.64, 0.66, 4.75, 0.68, 0.74, C.copper_pan);   // the pan, its handle
    const h = table(1.0, 1.2, 3.0, 1.9);
    for (let i = 0; i < 4; i++) { const u = 1.12 + i * 0.47; rb(u, h, 1.35, u + 0.38, h + 0.04, 1.75, C.mould); for (let a = 0; a < 2; a++) for (let b = 0; b < 2; b++) rb(u + 0.05 + a * 0.17, h + 0.02, 1.4 + b * 0.18, u + 0.15 + a * 0.17, h + 0.045, 1.52 + b * 0.18, C.paste); }
    shelf(0.4, 2.2, 0.75); shelf(0.4, 2.2, 1.1);
    for (let k = 0; k < 4; k++) jar(0.6 + k * 0.42, 0.14, 1.14, R.clay);
    for (let k = 0; k < 4; k++) rb(0.5 + k * 0.42, 0.79, 0.06, 0.82 + k * 0.42, 0.83, 0.24, C.paste);
    const h2 = table(4.9, 0.3, 5.8, 1.0);
    for (let k = 0; k < 3; k++) jar(5.05 + k * 0.28, 0.65, h2, R.clay);
    crew(r, [[2.0, 2.3, Math.PI, 'work'], [4.0, 1.6, Math.PI, 'work'], [1.3, 2.3, Math.PI, 'work']], 'artesano');
  },
  'workshop:grain'(r, L, W) {                                         // the panadería: a domed brick oven, the baker with his peel at its mouth, the kneading trough, loaves on shelves, flour sacks
    const R = VOX.props.room, C = R.trade, br = R.walls.brick;
    rb(1.8, 0, 0.2, 3.4, 0.45, 1.6, br, 0.03);
    disc(2.6, 0.9, 0.68, 0.45, 0.72, br); disc(2.6, 0.9, 0.56, 0.72, 0.92, br); disc(2.6, 0.9, 0.4, 0.92, 1.06, br); disc(2.6, 0.9, 0.2, 1.06, 1.14, br);   // the dome, round
    rb(2.42, 0.45, 1.5, 2.78, 0.7, 1.6, C.dark); rb(2.46, 0.45, 1.56, 2.74, 0.58, 1.61, R.fire);   // its mouth
    rb(1.9, 0.04, 1.6, 2.3, 0.4, 1.66, C.dark); for (let k = 0; k < 3; k++) rb(1.95, 0.06 + k * 0.1, 1.62, 2.25, 0.14 + k * 0.1, 1.64, R.wood);   // the wood under it
    table(3.8, 1.9, 5.4, 2.4, 0.3); trough(3.8, 1.9, 5.4, 2.4, 0.3, 0.48, C.dough);   // the kneading trough, the dough in it
    for (const y of [0.55, 0.95]) { rb(0, y, 0.4, 0.3, y + 0.04, 1.7, R.wood); for (let k = 0; k < 3; k++) piece('bread', 0.15, 0.6 + k * 0.42, y + 0.04, 0.3, k); }
    for (const y of [0.7, 1.1]) { rb(3.8, y, 0, 5.6, y + 0.04, 0.3, R.wood); for (let k = 0; k < 4; k++) piece('bread', 4.0 + k * 0.45, 0.15, y + 0.04, 0.3, k + 3); }
    for (let k = 0; k < 3; k++) piece('flour', 4.0 + k * 0.45, 0.6, 0, 0.42, k);
    const p = crew(r, [[2.6, 1.95, Math.PI, 'work'], [4.6, 2.75, Math.PI, 'work'], [1.3, 1.9, Math.PI, 'work']], 'artesano');
    if (p[0]) { rb(2.57, 0.48, 1.3, 2.63, 0.51, 1.85, R.wood); rb(2.45, 0.47, 1.3, 2.75, 0.5, 1.55, R.wood); }   // the peel, into the oven's mouth
  },
  'mill:meat'(r, L, W) {                                              // the tasajería, in a yard: thin strips drying on hanging racks, a salt table, barrels of salted meat
    const R = VOX.props.room, C = R.trade, meat = goodLook('cured_meat').col;
    for (const v of [0.8, 1.7]) {
      for (const u of [0.6, 4.4]) rb(u, 0, v - 0.05, u + 0.1, 1.5, v + 0.05, R.wood_dark);
      rb(0.6, 1.45, v - 0.04, 4.5, 1.51, v + 0.04, R.wood);
      for (let u = 0.85; u < 4.3; u += 0.16) { const c = hash(u.toFixed(2) + v) % 3 ? meat : darker(meat, 0.2); rb(u - 0.04, 0.78 + (hash('m' + u + v) % 3) * 0.06, v - 0.015, u + 0.04, 1.45, v + 0.015, c); }
    }
    const h = table(4.7, 2.0, 5.8, 2.7);
    rb(4.85, h, 2.1, 5.45, h + 0.06, 2.55, C.salt); rb(4.95, h + 0.06, 2.18, 5.3, h + 0.12, 2.45, C.salt); rb(5.05, h + 0.12, 2.25, 5.2, h + 0.17, 2.38, C.salt);
    for (const [u, v] of [[5.1, 0.55], [5.6, 0.55], [5.35, 1.05]]) barrel(u, v, meat);
    crew(r, [[2.5, 2.05, Math.PI, 'work'], [5.2, 3.05, Math.PI, 'work'], [1.5, 2.05, Math.PI, 'work']], 'liberto');
  },
  'workshop:meat'(r, L, W) {                                          // the chacinería: sausages and plain hams from the rail, a chopping block with cleavers, a brick hearth with its chimney, crocks of lard, slabs of cured meat
    const R = VOX.props.room, C = R.trade, br = R.walls.brick, meat = goodLook('cured_meat').col, sau = goodLook('sausages').col;
    rb(0.3, 1.5, 0.05, 3.3, 1.6, 0.25, R.wood_dark);
    for (let u = 0.55; u < 1.8; u += 0.24) { rb(u, 1.42, 0.13, u + 0.02, 1.5, 0.15, R.iron); for (let k = 0; k < 3 + (hash('s' + u) % 2); k++) { const y = 1.42 - k * 0.15; rb(u - 0.04, y - 0.12, 0.1, u + 0.06, y - 0.02, 0.18, k % 2 ? darker(sau, 0.12) : sau); rb(u - 0.02, y - 0.13, 0.12, u + 0.04, y - 0.12, 0.16, R.rope); rb(u - 0.02, y - 0.02, 0.12, u + 0.04, y, 0.16, R.rope); } }   // links, tied
    for (let u = 2.0; u < 3.2; u += 0.42) { rb(u, 1.42, 0.13, u + 0.02, 1.5, 0.15, R.iron); rb(u - 0.1, 1.18, 0.06, u + 0.12, 1.42, 0.22, darker(meat, 0.1)); rb(u - 0.16, 0.92, 0.04, u + 0.18, 1.2, 0.24, meat); }   // plain hams, no brand
    rb(4.2, 0, 0.1, 5.4, 0.6, 1.0, br, 0.03); rb(4.5, 0.1, 0.99, 5.1, 0.45, 1.02, C.dark); rb(4.6, 0.12, 1.0, 5.0, 0.34, 1.03, R.fire);
    rb(4.55, 0.6, 0.12, 5.05, R.wall_h + 0.1, 0.6, br, 0.03);          // the chimney up the wall
    for (const [a, b] of [[0.75, 1.42], [1.4, 1.42], [1.08, 1.82]]) rb(a, 0, b, a + 0.08, 0.2, b + 0.08, R.wood_dark); disc(1.1, 1.6, 0.36, 0.2, 0.42, R.wood); disc(1.1, 1.6, 0.3, 0.42, 0.44, C.mould);   // the chopping block: a stump on three legs
    for (const [u, v] of [[0.85, 1.5], [1.25, 1.65]]) { rb(u, 0.44, v, u + 0.18, 0.46, v + 0.1, R.iron); rb(u + 0.18, 0.44, v + 0.03, u + 0.34, 0.47, v + 0.07, R.wood_dark); }
    const h = table(2.3, 1.3, 3.5, 1.9);
    for (let k = 0; k < 3; k++) piece('cured_meat', 2.55 + k * 0.38, 1.6, h, 0.36, k);
    for (const v of [1.4, 1.85]) { rb(5.5, 0, v - 0.18, 5.86, 0.36, v + 0.18, R.clay); rb(5.54, 0.36, v - 0.14, 5.82, 0.38, v + 0.14, C.lard); }
    crew(r, [[1.1, 2.25, Math.PI, 'work'], [2.9, 2.25, Math.PI, 'work'], [4.8, 1.5, Math.PI, 'work']], 'artesano');
  },
  'mill:fish'(r, L, W) {                                              // the saladero, on the sand by the water: brine troughs with the fish laid in, split fish drying on a rack, barrels and baskets
    const R = VOX.props.room, C = R.trade, ft = R.floor_t;
    rb(-0.7, -ft, -0.2, -0.15, -0.02, W, R.floors.sand); rb(-2.2, -ft, -0.2, -0.7, -0.07, W, C.water, 0.02);   // the shore and the water beyond the yard's open side
    for (const [v0, v1] of [[0.5, 1.05], [1.3, 1.85]]) {
      for (const u of [1.05, 3.45]) for (const v of [v0 + 0.03, v1 - 0.1]) rb(u, 0, v, u + 0.07, 0.15, v + 0.07, R.wood_dark);
      trough(1.0, v0, 3.6, v1, 0.15, 0.45, C.brine);
      for (let u = 1.25; u < 3.4; u += 0.36) fish(u, (v0 + v1) / 2, 0.39, C.fish_split, true);
    }
    for (const u of [4.0, 5.8]) rb(u, 0, 0.08, u + 0.08, 1.45, 0.16, R.wood_dark);
    for (const y of [0.75, 1.35]) rb(4.0, y, 0.08, 5.88, y + 0.05, 0.16, R.wood);
    for (const y of [0.75, 1.35]) for (let u = 4.2; u < 5.75; u += 0.24) hung(u, 0.12, y, C.rack_fish, true);
    for (const u of [4.9, 5.45]) barrel(u, 1.5, C.fish_split);
    basket(4.5, 2.2, C.fish_fresh); basket(5.05, 2.3, C.fish_fresh);
    crew(r, [[2.3, 2.25, Math.PI, 'work'], [4.9, 0.75, Math.PI, 'carry']], 'liberto');
  },
  'workshop:fish'(r, L, W) {                                          // the ahumadero: fish on rods over a fire in a low brick pit, blocky smoke, baskets of smoked fish
    const R = VOX.props.room, C = R.trade, br = R.walls.brick;
    rb(1.0, 0, 0.4, 4.4, 0.4, 0.52, br, 0.03); rb(1.0, 0, 2.08, 4.4, 0.4, 2.2, br, 0.03); rb(1.0, 0, 0.52, 1.12, 0.4, 2.08, br, 0.03); rb(4.28, 0, 0.52, 4.4, 0.4, 2.08, br, 0.03);
    rb(1.12, 0, 0.52, 4.28, 0.03, 2.08, C.ash);
    for (let k = 0; k < 5; k++) { const u = 1.6 + k * 0.55; rb(u, 0.03, 1.2, u + 0.45, 0.12, 1.32, R.wood_dark); rb(u + 0.1, 0.12, 1.22, u + 0.3, 0.2, 1.3, R.fire); }
    for (const v of [0.9, 1.7]) {
      for (const u of [1.3, 4.0]) rb(u, 0, v - 0.05, u + 0.1, 1.55, v + 0.05, R.wood_dark);
      rb(1.3, 1.5, v - 0.04, 4.1, 1.56, v + 0.04, R.wood);
      for (let u = 1.6; u < 3.9; u += 0.3) hung(u, v, 1.5, C.fish_smoked);
    }
    if (!roomCold) for (let k = 0; k < 10; k++) { const u = 1.6 + (hash('sm' + k) % 25) / 10, v = 0.7 + (hash('sv' + k) % 12) / 10, y = 1.65 + (k % 4) * 0.14, s = 0.08 + (k % 3) * 0.04; rb(u - s, y, v - s, u + s, y + s * 2, v + s, C.smoke); }
    basket(5.0, 1.0, C.fish_smoked); basket(5.4, 1.6, C.fish_smoked);
    crew(r, [[4.8, 2.45, Math.PI, 'work'], [0.6, 1.4, Math.PI / 2, 'work']], 'liberto');
  },
  'mill:timber'(r, L, W) {                                            // the aserradero: a log over the saw pit, the top sawyer on it, the pitman below, the saw cutting down; stacks of logs and planks
    const R = VOX.props.room, C = R.trade, log = goodLook('timber_log').col, plank = goodLook('cut_timber').col;
    rb(1.8, -0.24, 1.0, 4.6, 0.004, 1.7, C.dark);                       // the pit
    for (const [a, b, c, d] of [[1.72, 0.92, 4.68, 1.0], [1.72, 1.7, 4.68, 1.78], [1.72, 1.0, 1.8, 1.7], [4.6, 1.0, 4.68, 1.7]]) rb(a, 0, b, c, 0.06, d, R.wood_dark);
    for (const u of [2.0, 4.2]) rb(u, 0.06, 0.95, u + 0.14, 0.14, 1.75, R.wood_dark);   // the cross timbers
    rb(1.6, 0.14, 1.2, 4.8, 0.44, 1.5, log, 0.02); rb(4.8, 0.16, 1.22, 4.82, 0.42, 1.48, plank);
    rb(3.08, -0.1, 1.33, 3.12, 1.2, 1.37, C.saw); rb(2.98, 1.2, 1.3, 3.22, 1.24, 1.4, R.wood); rb(2.98, -0.12, 1.3, 3.22, -0.08, 1.4, R.wood);   // the saw, upright through the log
    rb(0.4, 0, 0.15, 1.7, 0.3, 0.47, log, 0.02); rb(0.4, 0, 0.5, 1.7, 0.3, 0.82, darker(log, 0.1), 0.02); rb(0.45, 0.3, 0.33, 1.65, 0.6, 0.65, log, 0.02);   // the logs: two on the ground, one between them
    for (const [v0, v1, y] of [[0.15, 0.47, 0], [0.5, 0.82, 0], [0.33, 0.65, 0.3]]) rb(1.7, y + 0.04, v0 + 0.03, 1.72, y + 0.26, v1 - 0.03, plank);   // their cut ends
    for (let k = 0; k < 6; k++) rb(3.3, k * 0.1, 0.25, 5.6, k * 0.1 + 0.09, 0.85, k % 2 ? darker(plank, 0.08) : plank, 0.02);
    const [n, filled] = places(r);
    if (filled > 0) { const g = hand('liberto', r.name + 'top', 2.85, 1.35, -Math.PI / 2, 'work'); g.position.y = 0.44; }
    if (filled > 1) { const g = hand('liberto', r.name + 'pit', 3.35, 1.35, Math.PI / 2, 'carry'); g.position.y = -0.24; }
    for (let k = filled; k < n; k++) stool(1.0 + k * 0.5, 2.25);   // a stool for each sawyer missing
  },
  'mill:masonry'(r, L, W) { kilnYard(r, L, W, false); },
  'mill:tile'(r, L, W) { kilnYard(r, L, W, true); },
  'mill:stone'(r, L, W) {                                             // the calera: a squat open lime kiln of stone, coral rock heaped by it, the lime heaped white
    const R = VOX.props.room, C = R.trade, cu = 3.0, cv = 1.2;
    disc(cu, cv, 0.85, 0, 1.0, C.stone); disc(cu, cv, 0.7, 1.0, 1.25, C.stone_light);
    disc(cu, cv, 0.45, 1.2, 1.27, C.dark); rb(cu - 0.25, 1.27, cv - 0.25, cu + 0.25, 1.29, cv + 0.25, R.fire);   // open at the top, glowing
    rb(cu - 0.22, 0, cv + 0.78, cu + 0.22, 0.42, cv + 0.88, C.dark); rb(cu - 0.15, 0.02, cv + 0.84, cu + 0.15, 0.25, cv + 0.9, R.fire);   // the stoking mouth
    heap(1.0, 1.0, 0.75, C.coral); heap(5.0, 1.1, 0.7, C.lime);
    crew(r, [[3.0, 2.55, Math.PI, 'work'], [4.4, 2.2, Math.PI, 'work'], [1.8, 2.2, Math.PI, 'work']], 'liberto');
  },
  'workshop:tobacco'(r) {                                             // the tabaquería: rollers at a long table twisting cured leaf into dark rolls, loose leaf on it, the rolls tied and packed in open crates (concept_halls with Daniel's fix: twists, not sticks)
    const R = VOX.props.room, C = R.trade, W2 = R.works, h = table(1.2, 1.1, 4.2, 1.9);
    for (let k = 0; k < 9; k++) { const u = 1.35 + (hash('lf' + k) % 26) / 10, v = 1.2 + (hash('lv' + k) % 5) / 10; rb(u, h, v, u + 0.24, h + 0.01 + (k % 3) * 0.004, v + 0.13, [C.leaf_brown, W2.leaf_cured, W2.leaf_olive][k % 3]); }   // loose leaf, greenish to brown
    const list = [[1.6, 0.75, 0], [2.5, 0.75, 0], [3.4, 0.75, 0], [1.6, 2.25, Math.PI], [2.5, 2.25, Math.PI], [3.4, 2.25, Math.PI]];
    list.slice(0, places(r)[1]).forEach(([u, v]) => twist(u - 0.15, h, v < 1.5 ? 1.3 : 1.62));   // a roll in the making before each hand at work
    const held = (ROOM.goodsByRoom[roomB] || []).filter(g => g.good === r.makes).reduce((t, g) => t + g.qty, 0);
    let rolls = Math.min(W2.rolls_most, Math.ceil(held / W2.rolls_each)); r.shelved = r.makes;   // the crates hold the rolls the house has (studio QA four works, 7), not a lot as well
    for (const [u0, v0] of [[4.75, 0.3], [4.75, 1.05]]) { crate(u0, v0, u0 + 0.85, v0 + 0.55, 0.34); for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) for (const a of [0.08, 0.44]) if (rolls-- > 0) twist(u0 + a, 0.04 + i * 0.075, v0 + 0.1 + j * 0.11); }   // tied rolls in rows, layer on layer
    seatsAt(r, list, 'artesano', 0, true);
  },
  'workshop:iron'(r) {                                                // the herrería: a brick hearth under its hood, one leather bellows on a frame beside it, a big anvil on a stump, the quench tub, tongs and hammers on the wall, a rack of hoes and machetes (concept_halls with Daniel's fixes)
    const R = VOX.props.room, C = R.trade, W2 = R.works, br = R.walls.brick, iron = W2.anvil;
    rb(1.6, 0, 0, 2.8, 0.55, 0.8, br, 0.03); rb(1.75, 0.55, 0.12, 2.65, 0.6, 0.68, C.char); if (!roomCold) rb(1.95, 0.6, 0.25, 2.45, 0.68, 0.55, R.fire);   // the hearth and its fire
    for (const u of [1.6, 2.7]) rb(u, 0.55, 0.68, u + 0.1, 1.2, 0.8, br, 0.03);   // the hood's two piers
    rb(1.55, 1.2, 0, 2.85, 1.35, 0.85, br, 0.03); rb(1.7, 1.35, 0, 2.7, 1.65, 0.62, br, 0.03); rb(1.95, 1.65, 0, 2.45, 2.3, 0.38, br, 0.03);   // the hood, stepping in to the chimney
    for (const u of [0.72, 1.3]) for (const v of [0.36, 0.6]) rb(u, 0, v, u + 0.06, 0.4, v + 0.06, R.wood_dark);   // the bellows' frame
    for (let k = 0; k < 5; k++) {                                      // the bellows: a wedge, wide at the back, two boards and folds of leather between, narrowing to the pipe (studio QA four works, 3)
      const u = 0.6 + k * 0.17, w = 0.22 - k * 0.032, hg = 0.26 - k * 0.04;
      rb(u, 0.4, 0.51 - w, u + 0.17, 0.44, 0.51 + w, R.wood); rb(u, 0.44, 0.51 - w - 0.01, u + 0.17, 0.44 + hg, 0.51 + w + 0.01, k % 2 ? W2.leather_fold : W2.leather_light); rb(u, 0.44 + hg, 0.51 - w, u + 0.17, 0.48 + hg, 0.51 + w, R.wood);
    }
    rb(1.45, 0.45, 0.48, 1.64, 0.5, 0.54, R.iron);                     // its pipe into the hearth
    rb(0.54, 0.6, 0.48, 0.6, 1.3, 0.54, R.wood_dark); rb(0.53, 0.64, 0.46, 0.66, 0.7, 0.56, R.rope);   // the lever, tied to the top board
    disc(3.45, 1.5, 0.22, 0, 0.18, R.wood_dark);                       // the anvil on a low stump, its face at the smith's waist (studio QA four works, 4)
    rb(3.27, 0.18, 1.38, 3.63, 0.27, 1.62, iron); rb(3.33, 0.27, 1.43, 3.57, 0.34, 1.57, iron); rb(3.15, 0.34, 1.36, 3.7, 0.45, 1.64, iron); rb(3.7, 0.36, 1.44, 3.88, 0.43, 1.56, iron);
    if (!roomCold) rb(3.32, 0.45, 1.47, 3.52, 0.48, 1.53, R.fire);    // the iron on it, hot
    trough(4.05, 0.85, 4.65, 1.3, 0, 0.38, W2.quench);                 // the quench tub
    rb(0, 1.0, 1.1, 0.04, 1.06, 2.5, R.wood_dark);                     // tongs and hammers on the wall
    for (let k = 0; k < 4; k++) { const v = 1.25 + k * 0.32; if (k % 2) { rb(0.04, 0.62, v, 0.06, 1.0, v + 0.03, R.wood); rb(0.04, 0.58, v - 0.06, 0.09, 0.66, v + 0.09, R.iron); } else { rb(0.04, 0.55, v, 0.06, 1.0, v + 0.025, R.iron); rb(0.04, 0.55, v + 0.07, 0.06, 1.0, v + 0.095, R.iron); } }
    rack(r, 4.4, 5.85);
    crew(r, [[3.45, 2.05, Math.PI, 'work'], [1.0, 1.05, Math.PI, 'work'], [2.2, 1.35, Math.PI, 'work']], 'artesano');
  },
  'workshop:quina'(r) {                                               // the botica: shelves of blue-and-white jars, the counter with a mortar and a brass balance, bark and herbs drying on a rail, a brazier with a copper pot
    const R = VOX.props.room, W2 = R.works;
    for (const u0 of [0.3, 1.5]) {                                     // two cupboards, doors below, shelves above
      rb(u0, 0, 0, u0 + 1.1, 0.5, 0.42, R.wood, 0.02); rb(u0 + 0.54, 0.05, 0.42, u0 + 0.56, 0.45, 0.43, R.wood_dark);
      for (const u of [u0, u0 + 1.05]) rb(u, 0.5, 0, u + 0.05, 1.75, 0.32, R.wood_dark);
      for (let k = 0; k < 3; k++) { const y = 0.82 + k * 0.32; rb(u0, y - 0.04, 0, u0 + 1.1, y, 0.32, R.wood); for (let j = 0; j < 4; j++) albarelo(u0 + 0.17 + j * 0.25, y, 0.16, hash('al' + u0 + k + j)); }
    }
    const h = table(1.0, 1.55, 2.8, 2.05);                             // the counter
    disc(1.35, 1.8, 0.11, h, h + 0.12, R.trade.stone_light); rb(1.36, h + 0.08, 1.78, 1.4, h + 0.28, 1.82, R.trade.stone);   // the mortar and pestle
    rb(2.2, h, 1.72, 2.5, h + 0.03, 1.88, R.wood_dark); rb(2.34, h + 0.03, 1.78, 2.36, h + 0.3, 1.82, W2.brass); rb(2.16, h + 0.28, 1.79, 2.54, h + 0.3, 1.81, W2.brass);   // the balance: base, post, beam
    for (const u of [2.16, 2.48]) { rb(u + 0.02, h + 0.14, 1.8, u + 0.04, h + 0.28, 1.8 + 0.005, W2.brass); rb(u - 0.04, h + 0.12, 1.74, u + 0.1, h + 0.14, 1.86, W2.brass); }   // its cords and pans
    rb(3.1, 1.55, 0.05, 5.3, 1.6, 0.12, R.wood_dark);                  // the drying rail, bark and herbs hung from it
    for (let k = 0; k < 7; k++) {                                       // bundles hung by their stems: herbs leafy and widening, bark in curled strips of three lengths (studio QA four works, 8)
      const u = 3.25 + k * 0.29;
      if (k % 2) { rb(u + 0.04, 1.38, 0.1, u + 0.08, 1.55, 0.14, W2.herbs_dark); rb(u, 1.18, 0.07, u + 0.12, 1.38, 0.17, W2.herbs, 0.04); rb(u + 0.02, 1.1, 0.09, u + 0.1, 1.18, 0.15, W2.herbs_dark); }
      else for (let j = 0; j < 3; j++) rb(u + j * 0.04, 1.16 + j * 0.06, 0.09 + (j % 2) * 0.02, u + j * 0.04 + 0.03, 1.55, 0.13 + (j % 2) * 0.02, W2.bark);
      rb(u + 0.01, 1.45, 0.08, u + 0.11, 1.49, 0.18, R.rope);
    }
    disc(4.3, 1.4, 0.22, 0.4, 0.5, R.iron); for (const [a, b] of [[-0.16, -0.16], [0.12, -0.16], [-0.02, 0.15]]) rb(4.3 + a, 0, 1.4 + b, 4.3 + a + 0.04, 0.42, 1.4 + b + 0.04, R.iron);   // the brazier on three legs
    if (!roomCold) disc(4.3, 1.4, 0.15, 0.5, 0.54, R.fire);
    disc(4.3, 1.4, 0.11, 0.54, 0.58, R.copper); disc(4.3, 1.4, 0.15, 0.58, 0.68, R.copper); disc(4.3, 1.4, 0.11, 0.68, 0.73, R.copper); disc(4.3, 1.4, 0.09, 0.72, 0.735, goodLook('quina_extract').col);   // a round-bellied pot   // the copper pot, the extract in it
    crew(r, [[1.9, 1.15, 0, 'work'], [4.3, 2.0, Math.PI, 'work'], [2.6, 1.15, 0, 'work']], 'artesano');
  },
  'workshop:indigo'(r) {                                              // the tintorería: three vats of indigo, a copper of dye on a brick fire, cloth drying on poles in blues, a dyer lifting cloth from a vat on a pole
    const R = VOX.props.room, W2 = R.works, br = R.walls.brick, blues = W2.blues;
    for (const [u, v] of [[2.0, 2.35], [2.95, 2.7], [3.9, 2.35]]) vat(u, v, 0.32, 0.62);
    rb(4.3, 0, 0.35, 5.3, 0.45, 1.15, br, 0.03); rb(4.52, 0.02, 1.15, 5.08, 0.36, 1.17, R.trade.dark); rb(4.6, 0.05, 1.16, 5.0, 0.3, 1.19, roomCold ? R.trade.char : R.fire);   // the fire under the copper, in its dark mouth
    disc(4.8, 0.75, 0.32, 0.45, 0.75, R.copper); disc(4.8, 0.75, 0.27, 0.75, 0.77, W2.indigo);
    for (const u of [0.3, 3.9]) rb(u, 0, 0.32, u + 0.08, 1.75, 0.4, R.wood_dark); rb(0.3, 1.68, 0.3, 3.98, 1.74, 0.42, R.wood);   // the poles along the far wall
    for (let k = 0; k < 6; k++) { const u = 0.48 + k * 0.56; rb(u, 0.72 + (hash('cl' + k) % 4) * 0.06, 0.33, u + 0.44, 1.68, 0.39, blues[k % blues.length], 0.02); }
    for (const v of [0.9, 2.2]) rb(0.32, 0, v, 0.4, 1.75, v + 0.08, R.wood_dark); rb(0.3, 1.68, 0.9, 0.42, 1.74, 2.28, R.wood);   // and along the side
    for (let k = 0; k < 2; k++) { const v = 1.05 + k * 0.56; rb(0.33, 0.8 + k * 0.1, v, 0.39, 1.68, v + 0.44, blues[(k + 3) % blues.length], 0.02); }
    const out = crew(r, [[2.95, 2.0, 0, 'work'], [4.8, 1.55, Math.PI, 'work'], [1.6, 0.85, Math.PI, 'work']], 'liberto');
    if (out.length) {                                                  // the first hand lifts a cloth from the middle vat on his pole
      for (let k = 0; k < 14; k++) { const t = k / 13, v = 2.12 + t * 0.6, y = 0.5 + t * 0.94; rb(2.925, y, v, 2.975, y + 0.08, v + 0.07, R.wood_dark); }   // the pole, from his hands up over the vat (studio QA four works, 6)
      rb(2.84, 0.62, 2.68, 3.06, 1.44, 2.74, W2.indigo_wet, 0.02); rb(2.86, 1.0, 2.74, 3.04, 1.4, 2.76, W2.indigo);   // the wet cloth hanging from its tip into the vat
    }
  },
  'mill:gold'(r, L, W) { foundry(r, L, W, 'gold_bar'); },
  'mill:iron'(r, L, W) { foundry(r, L, W, 'iron_ingots'); },
  generic(r) {                                                        // a works with no room of its own yet: a plain work table and its places
    const R = VOX.props.room, h = table(1.0, 0.6, 3.0, 1.4);
    rb(1.3, h, 0.8, 1.7, h + 0.06, 1.0, R.iron); rb(2.2, h, 0.9, 2.6, h + 0.12, 1.2, goodLook(r.uses || r.makes || '').col);
    seatsAt(r, [[1.4, 1.75], [2.5, 1.75], [3.35, 1.0, -Math.PI / 2], [0.65, 1.0, Math.PI / 2]], 'artesano', Math.PI, false);
  },
};
let roomCold = false;
function buildRoom() {                                               // the room of the building roomB of ROOM, into boxes
  const R = VOX.props.room, rooms = ROOM.buildings || [], r = Object.assign({ type: 'mill', workers: 0, room_for: 0, made: [] }, rooms[roomB] || {});
  r.label = r.name; r.name = ROOM.name + '·' + roomB;
  roomCold = r.condition === 'razed';
  const K = roomKind(r), [L, W] = roomSize(r), H = R.wall_h, t = R.wall_t, ft = R.floor_t, wall = roomCold ? R.walls.soot : R.walls[K.wall] || R.walls.plaster, floor = R.floors[K.floor] || R.floors.earth;
  const warm = { fire: R.fire, melt: R.trade.gold_melt }; if (roomCold) { R.fire = R.trade.char; R.trade.gold_melt = R.trade.cold; }   // a razed works: its fires out (restored below)
  rb(-t, -ft, -t, L, 0, W, floor, 0.02);
  if (K.tiles) for (let i = 0; i * K.tiles < L; i++) for (let j = (i % 2); j * K.tiles < W; j += 2) rb(i * K.tiles, 0, j * K.tiles, Math.min(L, (i + 1) * K.tiles), 0.004, Math.min(W, (j + 1) * K.tiles), R.floors.tile_light, 0.02);   // a tiled floor, light and dark (the halls; studio QA halls, 11)
  const S = R.settings, set = K.setting || 'room';
  if (set === 'yard') {                                              // open to the sky: a low rail fence along the far edges, grass by it
    const Y = S.yard, fh = Y.fence_h;
    for (let u = 0; u <= L; u += Y.post_every) rb(u - 0.04, 0, -0.12, u + 0.04, fh, -0.04, R.wood_dark);
    if (!K.water) for (let v = Y.post_every; v <= W; v += Y.post_every) rb(-0.12, 0, v - 0.04, -0.04, fh, v + 0.04, R.wood_dark);   // no fence on the water's side
    for (const y of [fh * 0.45, fh - 0.06]) { rb(-0.1, y, -0.1, L, y + 0.05, -0.06, R.wood); if (!K.water) rb(-0.1, y, -0.1, -0.06, y + 0.05, W, R.wood); }
    for (let k = 0; k < 14; k++) { const along = k % 2, a = 0.3 + (hash('t' + k) % 100) / 100 * ((along ? W : L) - 0.6), u = along ? 0.06 : a, v = along ? a : 0.06; rb(u - 0.06, 0, v - 0.06, u + 0.06, 0.08 + (k % 3) * 0.03, v + 0.06, Y.tuft, 0.04); }
  } else if (set === 'shed') {                                       // roofed, open-sided, cut away: posts on the far edges, eaves, a strip of roof, rafter stubs; slats if asked
    const Sh = S.shed, pw = Sh.post, e = Sh.eave;
    for (let u = -t; u < L - 0.1; u += Sh.post_every) rb(u, 0, -t, u + pw, H, -t + pw, R.wood_dark);
    for (let v = Sh.post_every - t; v < W - 0.1; v += Sh.post_every) rb(-t, 0, v, -t + pw, H, v + pw, R.wood_dark);
    rb(L - pw, 0, -t, L, H, -t + pw, R.wood_dark); rb(-t, 0, W - pw, -t + pw, H, W, R.wood_dark);
    rb(-t, H - 0.12, -t, L, H, -t + pw, R.wood_dark); rb(-t, H - 0.12, -t, -t + pw, H, W, R.wood_dark);   // the eaves' beams
    for (let u = Sh.rafter_every; u < L - 0.2; u += Sh.rafter_every) rb(u, H, -t, u + 0.07, H + 0.08, Sh.rafter_len, R.wood);   // the rafters, cut
    for (let v = Sh.rafter_every; v < W - 0.2; v += Sh.rafter_every) rb(-t, H, v, Sh.rafter_len, H + 0.08, v + 0.07, R.wood);
    rb(-t - 0.1, H + 0.08, -t - 0.1, L + 0.1, H + 0.2, e, Sh.roof, 0.04); rb(-t - 0.1, H + 0.08, e, e, H + 0.2, W + 0.1, Sh.roof, 0.04);   // the roof, a strip over the far edges
    if (K.slats) { for (let u = 0; u < L; u += Sh.slat + Sh.gap) rb(u, 0.1, -t, u + Sh.slat, H - 0.12, -t + 0.06, wall, 0.03); for (let v = 0; v < W; v += Sh.slat + Sh.gap) rb(-t, 0.1, v, -t + 0.06, H - 0.12, v + Sh.slat, wall, 0.03); }
  } else { rb(-t, 0, -t, L, H, 0, wall, 0.02); rb(-t, 0, 0, 0, H, W, wall, 0.02); }
  if (K.thatch) {
    rb(-t - 0.1, H, -t - 0.1, L + 0.2, H + 0.18, 0.5, R.thatch, 0.04); rb(-t - 0.1, H, 0, 0.5, H + 0.18, W + 0.2, R.thatch, 0.04);
    rb(-t - 0.1, H + 0.18, -t - 0.1, L + 0.2, H + 0.3, 0.2, darker(R.thatch, 0.1)); rb(-t - 0.1, H + 0.18, 0, 0.2, H + 0.3, W + 0.2, darker(R.thatch, 0.1));
  }
  (ROOMS[r.type + ':' + r.chain] || ROOMS[r.type] || ROOMS.generic)(r, L, W);
  if (r.type !== 'bodega') {                                         // the house's goods that belong to this works, in lots by the near edge; this turn's make on its own bench by the door (studio QA, finding 8)
    const slots = [[0.35, W - 1.0], [1.8, W - 1.0], [0.35, 2.4]];
    (ROOM.goodsByRoom[roomB] || []).filter(g => g.good !== r.shelved).slice(0, slots.length).forEach((g, k) => lot(g.good, g.qty, slots[k][0], slots[k][1], 3, 2));
    if ((r.made || []).length) {
      const u0 = L - 1.6, v0 = W - 0.9, h = table(u0, v0, u0 + 1.3, v0 + 0.6, R.scale.bench);
      r.made.slice(0, 2).forEach((g, j) => { const n = Math.min(3, Math.ceil(g.qty / goodLook(g.good).per)); for (let k = 0; k < n; k++) piece(g.good, u0 + 0.25 + (j * 3 + k) * 0.21, v0 + 0.3, h, 0.3, k); });
    }
  }
  R.fire = warm.fire; R.trade.gold_melt = warm.melt;
  if (roomB === ROOM.chestRoom) chest(r.type === 'bodega' ? L - 0.6 : 3.6, r.type === 'bodega' ? W - 0.6 : W - 0.7, ROOM.gold, ROOM.bankrupt);
}
function roomPeople() {                                              // the room's hands, as one instanced mesh, posed once
  if (roomMesh) { scene.remove(roomMesh); roomMesh.dispose(); }
  const parts = []; for (const g of roomFigs) { g.updateMatrixWorld(true); parts.push(...g.userData.parts); }
  if (!roomGeo) { roomGeo = new THREE.BoxGeometry(1, 1, 1); roomGeo.translate(0, -0.5, 0); }
  roomMesh = new THREE.InstancedMesh(roomGeo, clouded(new THREE.MeshLambertMaterial()), Math.max(1, parts.length));
  parts.forEach((p, i) => { pMat.copy(p.matrixWorld).scale(p.userData.size); roomMesh.setMatrixAt(i, pMat); pCol.set(p.userData.colour); roomMesh.setColorAt(i, pCol); });
  roomMesh.count = parts.length; roomMesh.castShadow = true; roomMesh.receiveShadow = true; roomMesh.frustumCulled = false;
  scene.add(roomMesh);
}
function roomTake(d) {                                               // the route's house, each of its goods given to the room of the works that takes it in or makes it
  const rooms = d.buildings || [], by = rooms.map(() => []), bod = rooms.findIndex(b => b.type === 'bodega');
  if (!rooms.length) by.push([]);
  for (const g of d.goods || []) { let k = rooms.findIndex(b => b.uses === g.good || b.makes === g.good); if (k < 0) k = bod >= 0 ? bod : 0; by[k].push(g); }
  d.goodsByRoom = by;
  d.ownLot = bod >= 0 && by[bod].length ? by[bod] : null;            // a bodega's house keeps its own goods in its first bay
  d.chestRoom = bod >= 0 ? bod : 0;
  return d;
}
function roomHud() {
  if (HALL_Q) { hallHud(); return; }
  const d = ROOM, r = (d.buildings || [])[roomB] || {}, n = (d.buildings || []).length, [pn, pf] = places(r);
  const goods = l => (l || []).map(g => g.name + ' ' + fmt(g.qty)).join(', ');
  $('hud').innerHTML = '<b>' + d.name + '</b>' + (d.sample ? ' (no es de la partida)' : '') + ' · ' + (r.name || 'casa') + ({ razed: ' (arrasada)', damaged: ' (dañada)' }[r.condition] || '') + (n > 1 ? ' (' + (roomB + 1) + ' de ' + n + ')' : '') + (d.sample ? '' : ' · turno ' + d.turn)
    + '<br>caudal ' + fmt(d.gold) + ' pesos' + (d.bankrupt ? ' · <b>en quiebra</b>' : '') + ' · entra ' + fmt(d.income) + ', sale ' + fmt(d.costs)
    + (r.type === 'bodega' ? '<br>llena ' + fmt(r.used) + ' de ' + fmt(r.capacity) + ' · ' + fmt(r.dock_workers) + ' estibadores, ' + fmt(r.clerks) + ' escribientes'
      : '<br>' + fmt(r.workers) + ' brazos de ' + fmt(r.room_for) + ' (' + pf + ' de ' + pn + (pn === 1 ? ' puesto)' : ' puestos)') + ((r.made || []).length ? ' · hizo ' + goods(r.made) : ''))
    + ((d.stored || []).length ? '<br>en bodegas ajenas: ' + goods(d.stored) : '') + backLink();
  $('hud').classList.remove('hide');
}
function hallTake(d) {                                               // a hall as a house of one room, with no goods and no cash of a house's own
  return { name: d.name, turn: d.turn, home: d.home, hall: d, goodsByRoom: [[]], chestRoom: -1,
    buildings: [{ type: 'hall', chain: d.hall, name: d.hall === 'cabildo' ? 'sala capitular' : 'sala de audiencias', workers: 0, room_for: 0 }] };
}
function roomBack() { const h = ROOM && ROOM.home; return (Q.get('seat') === '1' ? '/play3d' : '/vista3d') + (h ? '?at=' + h[0] + ',' + h[1] + ',14' : ''); }   // the building in the city, where Esc and the panel's link lead
const EMBED = Q.get('embed') === '1' && window.parent !== window;       // the room shown in a frame of the seat's screen: no way back of its own
function backLink() { return BARE || EMBED ? '' : '<br><a class="back" href="' + roomBack() + '">← volver a la ciudad (esc)</a>'; }   // clickable: Esc needs the page to have the keyboard
function hallHud() {
  const d = ROOM.hall, pct = n => (Math.round((n || 0) * 10) / 10).toLocaleString('es-CO') + '%', list = l => l.join(', ');
  const rates = l => list((l || []).map(t => t.name + ' ' + pct(t.rate)));
  let s = '<b>' + d.name + '</b> · ' + ROOM.buildings[0].name + ' · turno ' + d.turn;
  if (d.hall === 'cabildo') {
    const al = (d.seats || []).filter(x => x.office === 'alcalde').map(x => x.house), rg = (d.seats || []).filter(x => x.office !== 'alcalde').map(x => x.house);
    s += al.length || rg.length ? '<br>alcaldes: ' + (list(al) || '—') + '<br>regidores: ' + (list(rg) || '—') : '<br>sin cabildo elegido todavía';
    s += '<br>elección en el turno ' + (d.next_election ?? '—') + ((d.candidates || []).length ? ' · candidatos: ' + list(d.candidates) : '');
    if ((d.last_result || []).length) s += '<br>última votación: ' + list(d.last_result.slice(0, 4).map(x => x.house + ' ' + x.votes + (x.votes === 1 ? ' voto' : ' votos'))) + (d.last_result.length > 4 ? '…' : '');
    s += '<br>' + (d.motions ? fmt(d.motions) + (d.motions === 1 ? ' moción' : ' mociones') : 'ninguna moción') + ' · ' + ((d.tasas || []).length ? 'tasas: ' + list(d.tasas.map(t => t.name + ' a ' + t.cap.toLocaleString('es-CO') + ' pesos' + (t.until != null ? ' hasta el turno ' + t.until : ''))) : 'sin tasas');
  } else {
    const bad = (d.standing || []).filter(x => !x.ok).map(x => x.what);
    s += '<br>' + (d.governor || 'sin gobernador') + (d.term != null ? ' · mandato ' + d.term + ', quedan ' + d.turns_left + ' turnos' : '')
      + '<br>tesoro ' + fmt(d.treasury) + ' pesos · impuesto ' + pct(d.tax_rate) + ' · situado ' + fmt(d.situado) + ' pesos · guarnición ' + fmt(d.garrison) + ' pesos'
      + '<br>gasto: ' + list((d.budget || []).map(b => b.line + ' ' + fmt(b.spend) + ' pesos, rinde ' + b.effect + '%'))
      + ((d.import_tariffs || []).length ? '<br>aranceles de entrada: ' + rates(d.import_tariffs) : '') + ((d.export_tariffs || []).length ? '<br>de salida: ' + rates(d.export_tariffs) : '')
      + '<br>' + (d.petitions ? fmt(d.petitions) + (d.petitions === 1 ? ' petición abierta' : ' peticiones abiertas') : 'ninguna petición abierta') + ((d.built || []).length ? ' · ha construido: ' + list(d.built) : '')
      + '<br>residencia' + (d.audit_turn != null ? ' (turno ' + d.audit_turn + ')' : '') + ': ' + (bad.length ? 'en falta en ' + list(bad) : 'en regla');
  }
  $('hud').innerHTML = s + backLink(); $('hud').classList.remove('hide');
}
async function roomLoad(first) {
  const d = HALL_Q ? hallTake(await getJSON('/api/spectate/hall/' + encodeURIComponent(HALL_Q)))
    : roomTake(await getJSON(WORK_Q ? '/api/spectate/sample/' + WORK_Q.replace(':', '/') : '/api/spectate/house/' + encodeURIComponent(ROOM_Q)));
  if (!first && ROOM && d.turn === ROOM.turn) return;
  ROOM = d; roomB = Math.min(roomB, Math.max(0, (d.buildings || []).length - 1));
  roomBuild(first);
}
function roomBuild(first) {
  const r = (ROOM.buildings || [])[roomB] || {}, [L, W] = roomSize(r);
  TG = null; PLAN = true; VS = 1; SIM_COLS = COLS = Math.ceil(L + RO * 2 + (r.type === 'farm' ? 5 : 0)); SIM_ROWS = ROWS = Math.ceil(W + RO * 2);
  MAP = { kind: 'plan', cols: COLS, rows: ROWS, vs: 1, tiles: new Array(COLS * ROWS).fill(T.STREET), placements: [] };
  roomFigs = [];
  buildCity(true);
  const RL = VOX.props.room.light || {};                              // the room's own light: warm, low from the left (the concepts)
  if (RL.sun_dir) { sunDay = new THREE.Vector3(...RL.sun_dir).normalize(); placeSun(0); }
  if (RL.sky) { hemi.color.set(RL.sky); hemi.groundColor.set(RL.ground || '#6a5440'); }
  roomPeople();
  roomHud();
  if (first || roomBuild.was !== roomB) look(RO + L / 2 + (r.type === 'farm' ? 1.2 : 0), RO + W / 2, Math.max(L, W) * 2.3 + (r.type === 'farm' ? 3 : 0));
  roomBuild.was = roomB;
  document.body.dataset.boxes = String(boxes.length);
}
async function bootRoom() {
  scene.background = new THREE.Color(VOX.props.room.backdrop || '#2a221c');
  try { await roomLoad(true); }
  catch (e) { $('hud').classList.remove('hide'); $('hud').textContent = (HALL_Q ? 'No hay sala ' + HALL_Q : 'No hay casa ' + ROOM_Q) + ' (' + e.message + ')'; document.body.dataset.ready = '1'; return; }
  $('help').textContent = (HALL_Q ? '' : '←/→: otra obra de la casa · ') + 'arrastrar: girar · rueda: acercar · esc: volver a la ciudad';
  window.addEventListener('keydown', e => {
    const n = (ROOM.buildings || []).length;
    if (e.key === 'ArrowRight' && n > 1) { roomB = (roomB + 1) % n; roomBuild(); }
    else if (e.key === 'ArrowLeft' && n > 1) { roomB = (roomB + n - 1) % n; roomBuild(); }
    else if (e.key === 'Escape') { if (EMBED) parent.postMessage({ seat: 'room-close' }, location.origin); else location.href = roomBack(); }   // in the seat's frame (static/seat/dock.js) the dock closes it
  });
  setInterval(() => roomLoad(false).catch(() => {}), 4000);           // another page plays the turns: the room follows the log
  renderer.setAnimationLoop(() => { controls.update(); cityGroups(); renderer.render(scene, camera); });
  showHelp();
  document.body.dataset.ready = '1';
}

/* ---------------------------------------------------------------- camera */
const VIEW_DIR = new THREE.Vector3(1, 1.15, 1).normalize();        // the isometric eye: high column, high row
/* The contact sheet's own small map: every sprite id that is not a person, in the order of kinds.rules so like stands
   by like; an ordinary house three times, since its colour and its wing go by its place. Pages of SHEET_W by SHEET_D tiles. */
const SHEET_W = 32, SHEET_D = 26, sheetTags = [];
function sheetMap(page) {
  const rules = (VOX.kinds && VOX.kinds.rules) || [], order = id => { const k = rules.indexOf(ruleFor(id)); return k < 0 ? rules.length : k; };
  const small = id => { const fp = SPR[id].footprint || [1, 1]; return fp[0] <= 2 && fp[1] <= 2 ? 1 : 0; };   // small things go last, on pages of their own
  const ids = Object.keys(SPR).filter(id => SPR[id].kind !== 'people').sort((a, b) => small(a) - small(b) || order(a) - order(b) || (a < b ? -1 : 1));
  const pages = [[]];
  let x = 2, z = 2, rowD = 0;
  for (const id of ids) {
    const fp = SPR[id].footprint || [1, 1], w = Math.max(1, fp[0]), d = Math.max(1, fp[1]);
    const house = ruleFor(id).body === 'lime' && SPR[id].kind === 'buildings', n = house ? 3 : 1, span = n * (w + 1) + 1;
    const size = w >= 9 || d >= 9 ? 2 : w <= 2 && d <= 2 ? 0 : 1, last = pages[pages.length - 1];   // a great piece has a page to itself; small things share small pages, so the eye can come near
    if ((size === 2 || last.size !== size) && last.length) { pages.push([]); x = 2; z = 2; rowD = 0; }
    pages[pages.length - 1].size = size;
    if (x + span > (size ? SHEET_W : 20) - 1) { x = 2; z += rowD + (size ? 5 : 3); rowD = 0; }
    if (z + d > (size ? SHEET_D - 6 : 16)) { pages.push([]); pages[pages.length - 1].size = size; x = 2; z = 2; rowD = 0; }   // nothing near the page's foot, where a label would fall off it
    for (let k = 0; k < n; k++) pages[pages.length - 1].push({ sprite: id, c: x + k * (w + 1), r: z, w, d, tag: k === 0 ? id : '' });
    x += span + (w > 5 ? 5 : size ? 3 : 2); rowD = Math.max(rowD, d);
  }
  const mine = pages[Math.min(pages.length, Math.max(1, page)) - 1];
  document.body.dataset.sheetPages = String(pages.length);
  for (const t of sheetTags) t.el.remove();
  sheetTags.length = 0;
  for (const p of mine) if (p.tag) {
    const el = document.createElement('div'); el.className = 'tag'; el.textContent = p.tag; $('labels').appendChild(el);
    sheetTags.push({ el, plot: { c: p.c + (ruleFor(p.sprite).body === 'lime' && SPR[p.sprite].kind === 'buildings' ? p.w + 1 : 0), r: p.r, w: p.w, d: p.d } });   // a house's label goes with the middle one of its three
  }
  $('hud').innerHTML = 'Vista 3D · <b>hoja de contacto ' + Math.min(pages.length, Math.max(1, page)) + ' de ' + pages.length + '</b> · ' + (n => n + (n === 1 ? ' pieza' : ' piezas'))(mine.filter(p => p.tag).length);
  const cols = Math.max(8, ...mine.map(q => Math.ceil(q.c + q.w) + 3)), rows = Math.max(8, ...mine.map(q => Math.ceil(q.r + q.d) + 4));   // the board is only as large as its pieces
  return { kind: 'plan', cols, rows, vs: 1, tiles: new Array(cols * rows).fill(T.STREET), placements: mine };
}
function renderSheetTags() {
  for (const t of sheetTags) {                                       // over its own piece, just above its highest block (on the ground in front, the next row's houses covered it and it read as theirs: studio QA, 2026-12-18)
    if (t.y == null) { const q = t.plot; let y = 0; for (const b of boxes.concat(dynBoxes)) { const x = (b[0] + b[3]) / 2, z = (b[2] + b[5]) / 2; if (x >= q.c && x <= q.c + q.w && z >= q.r && z <= q.r + q.d && b[4] > y) y = b[4]; } t.y = y + 0.25; }   // ships and trees are in the moving set
    v3.set(t.plot.c + t.plot.w / 2, t.y, t.plot.r + t.plot.d / 2).project(camera);
    t.el.style.left = ((v3.x + 1) / 2 * SW) + 'px'; t.el.style.top = ((1 - v3.y) / 2 * SH) + 'px';
  }
}
function look(c, r, dist, dir) {
  controls.target.set(c, 0, r);
  camera.position.copy(controls.target).addScaledVector(dir || VIEW_DIR, dist);
  controls.update();
}
function fitAll() { look(COLS / 2, ROWS / 2 + ROWS * 0.06, Math.max(COLS, ROWS) * 1.5); }
function goPlaza() {
  const pm = MAP.plaza_mayor, lm = (MAP.landmarks || {}).plaza || [SIM_COLS / 2, SIM_ROWS / 2];
  if (pm) look((pm[0] + pm[2] / 2) * VS, (pm[1] + pm[3] / 2) * VS, 34);
  else look(lm[0] * VS, lm[1] * VS, 34);
}
const SHOTS = {                                                     // fixed views for tools/qa/shots3d.py
  all: () => fitAll(),
  plaza: () => goPlaza(),
  close: () => { goPlaza(); look(controls.target.x, controls.target.z, 12); },
  harbour: () => { const d = (MAP.landmarks || {}).dock || [9, 38]; look(d[0] * VS, d[1] * VS, 30); },
  follow: () => { goPlaza(); setFollow(true); },
  back: () => { goPlaza(); camera.position.set(controls.target.x - VIEW_DIR.x * 22, VIEW_DIR.y * 22, controls.target.z - VIEW_DIR.z * 22); controls.update(); },   // the town from behind: the walls the usual view never shows
  street: () => { goPlaza(); controls.target.y = 0; camera.position.set(controls.target.x + 7, 2.2, controls.target.z + 9); controls.update(); },
};

/* Into a building from the city (plan D): a double-click on the Cabildo or the palace opens its hall, on a head's
   own house its room; i with no one followed opens the hall the eye is on. The building is found by its footprint
   on the map (MAP.placements), the house by its head's home on that footprint. */
const HALL_SPRITES = [['cabildo', /^cabildo/], ['gobernador', /^(casa_gobierno|palacio)/]];
function hallOf(p) { const h = p && p.landmark ? HALL_SPRITES.find(([, re]) => re.test(p.sprite)) : null; return h ? h[0] : null; }
function hallNear(x, z, most = 12) {                                 // the hall whose building is nearest (x, z), within `most` tiles
  let best = null, bd = most;
  for (const p of MAP.placements || []) { const h = hallOf(p); if (!h) continue; const d = Math.hypot(p.c + (p.w || 1) / 2 - x, p.r + (p.d || 1) / 2 - z); if (d < bd) { bd = d; best = h; } }
  return best;
}
function buildingAt(x, z) {                                          // the smallest placement whose footprint (half a tile of eaves round it) holds (x, z)
  let best = null;
  for (const p of MAP.placements || []) { const w = p.w || 1, d = p.d || 1; if (x >= p.c - 0.5 && x <= p.c + w + 0.5 && z >= p.r - 0.5 && z <= p.r + d + 0.5 && (!best || w * d < (best.w || 1) * (best.d || 1))) best = p; }
  return best;
}
function goIn(url) { location.href = SEAT ? url + '&seat=1' : url; }   // into a room or hall; from the seat its way back leads to the seat
function enterAt(x, z) {                                             // the URL inside the building at (x, z), or null
  const p = buildingAt(x, z); if (!p) return null;
  const h = hallOf(p); if (h) return '/vista3d?hall=' + h;
  let who = null, wd = HOUSE_NEAR;                                    // a head's house: the building nearest his home (homes are street spots by a house, not on it)
  for (const a of actors.values()) { if (!a.house || !a.home) continue; const [q, d] = houseOf(a); if (q === p && d <= wd) { who = a; wd = d; } }
  return who ? '/vista3d?room=' + encodeURIComponent(who.name) : null;
}
const PICK = { waist: 0.55, person: 0.45 };                          // a person is picked by the ray at this share of his height, within this many tiles
const HOUSE_NEAR = 3;                                                // tiles from a head's home to his house at most; further, he has none to click
function footDist(p, x, z) { const dx = Math.max(p.c - x, 0, x - (p.c + (p.w || 1))), dz = Math.max(p.r - z, 0, z - (p.r + (p.d || 1))); return Math.hypot(dx, dz); }
function houseOf(a) {                                                // [the building nearest the head's home, how far], kept until the map or the home changes
  const key = a.home[0] + ',' + a.home[1];
  if (a.houseFor === MAP.placements && a.houseKey === key) return a.houseAt;
  let best = null, bd = Infinity; const x = a.home[0] / VS + 0.5, z = a.home[1] / VS + 0.5;
  for (const p of MAP.placements || []) { if (p.landmark || p.wall) continue; const d = footDist(p, x, z); if (d < bd) { bd = d; best = p; } }
  a.houseFor = MAP.placements; a.houseKey = key; a.houseAt = [best, bd]; return a.houseAt;
}
if (Q.get('probe') === '1') window.__enter = { enterAt, buildingAt, houseOf, hallNear, actors };   // for QA: what a double-click at (x, z) opens
renderer.domElement.addEventListener('dblclick', e => {
  if (ROOM_Q || SHEET || !cityMesh) return;
  const b = renderer.domElement.getBoundingClientRect(), m = new THREE.Vector2(((e.clientX - b.left) / b.width) * 2 - 1, -((e.clientY - b.top) / b.height) * 2 + 1);
  const rc = new THREE.Raycaster(); rc.setFromCamera(m, camera);
  const R0 = rc.ray, hit = rc.intersectObject(cityMesh, false)[0];
  let url = null;
  if (R0.direction.y < 0) {                                          // a head of house double-clicked: his house. The ray at his waist's height, the nearest head to it
    const t = (PICK.waist * VOX.scale.person_height - R0.origin.y) / R0.direction.y, x = R0.origin.x + R0.direction.x * t, z = R0.origin.z + R0.direction.z * t;
    let bd = PICK.person, who = null;
    for (const a of actors.values()) { if (!a.house || a.in) continue; const d = Math.hypot(a.x - x, a.z - z); if (d < bd && (!hit || hit.distance > t - 0.5)) { bd = d; who = a; } }   // not one hidden behind a building
    if (who) url = '/vista3d?room=' + encodeURIComponent(who.name);
  }
  if (!url && hit) url = enterAt(hit.point.x / VS, hit.point.z / VS);
  if (url) goIn(url);
});

window.addEventListener('keydown', e => {
  if (ROOM_Q) return;                                                // a room has its own keys (bootRoom)
  if (e.target && e.target.closest && e.target.closest('input, select, textarea, [contenteditable]')) return;   // typing in a field (the seat's desk) is not a key for the city
  if (SEAT && (e.key === ' ' || e.key === 'ArrowRight')) return;    // the seat's turn passes only through the desk
  if (e.key === ' ') { paused = !paused; renderHud(); e.preventDefault(); }
  else if (e.key === 'ArrowRight') step();
  else if (e.key === 'c' || e.key === 'C') setFollow(!follow);
  else if ((e.key === 'i' || e.key === 'I') && followed && followed.house) goIn('/vista3d?room=' + encodeURIComponent(followed.name));   // into the followed head's house (plan D)
  else if (e.key === 'i' || e.key === 'I') { const h = hallNear(controls.target.x, controls.target.z); if (h) goIn('/vista3d?hall=' + h); }   // no one followed: into the Cabildo or the palace the eye is on
  else if ((e.key === 'm' || e.key === 'M') && (AMB || MUSIC)) {     // all sound on or off together, as /spectate
    const on = MUSIC ? Music.toggle() : Ambience.toggle();
    if (MUSIC && AMB && (Ambience.state() === 'muted') === on) Ambience.toggle();
    renderHud();
  }
  else if (e.key === 'f') { setFollow(false); fitAll(); }
  else if (e.key === 'n' || e.key === 'N') SOUNDMAP = !SOUNDMAP;    // the sound map: what is heard and where from (A6)
  else if (e.key === '0') { setFollow(false); goPlaza(); }
  else if (e.key === 'h' || e.key === 'H' || e.key === '?') showHelp();
  else if (e.key === '+' || e.key === '=') SPEED = Math.max(3, SPEED - 1);
  else if (e.key === '-') SPEED = Math.min(60, SPEED + 1);
});

/* ---------------------------------------------------------------- boot */
async function loadMap() {
  const tj = performance.now();
  MAP = await getJSON('/api/spectate/map');
  const fetched = Math.round(performance.now() - tj);
  PLAN = MAP.kind === 'plan';
  SIM_COLS = MAP.cols; SIM_ROWS = MAP.rows; VS = MAP.vs || 1;
  COLS = SIM_COLS * VS; ROWS = SIM_ROWS * VS;
  mapRev = MAP.rev || null;
  const tw = performance.now(), steps = []; let ts = tw;
  const frame = () => { steps.push(Math.round(performance.now() - ts)); return SHOT ? null : new Promise(r => { requestAnimationFrame(r); setTimeout(r, 60); }).then(() => { ts = performance.now(); }); };   // the work is spread over three frames, so no one frame waits for all of it (a redraw froze the picture for half a second: studio QA, 2026-12-16)
  window.__rebuild = {};
  { const it = tileMaker(); let ms = 0; for (;;) { const t = performance.now(), d = it.next().done; ms += performance.now() - t; if (d) break; await frame(); } window.__rebuild.walk = Math.round(ms); }   // the tile and walk grids, cut by time (plan C3); the old ones serve until the new are whole
  await frame();
  { const it = groundMaker(); let ms = 0; for (;;) { const t = performance.now(), d = it.next().done; ms += performance.now() - t; if (d) break; await frame(); } window.__rebuild.ground = Math.round(ms); }   // cut by time (plan C3)
  await frame();
  if (SHOT) buildCity(true); else await buildCitySpread(frame);
  await frame();                                                     // the bay in a frame of its own
  let bk; { const it = bayKeyMaker(); let r, ms = 0; for (;;) { const t = performance.now(); r = it.next(); ms += performance.now() - t; if (r.done) break; await frame(); } bk = r.value; window.__rebuild.bayKey = Math.round(ms); }
  await frame();
  if (bk !== bayKeyWas || !bay) { const it = bayMaker(); let ms = 0; for (;;) { const t = performance.now(), d = it.next().done; ms += performance.now() - t; if (d) break; await frame(); } bayKeyWas = bk; window.__rebuild.bay = Math.round(ms); }
  else { bayOcc(bay.occ); window.__rebuild.bay = 0; }   // the same water and the same things in it: the bay is kept, and the boats sail on (it was built again at every turn of the 1586 layer, 50 to 250 ms, and the boats went back to their moorings)                                                        // the boats' water, the course in, the berths and moorings (A5)
  steps.push(Math.round(performance.now() - ts)); window.__rebuild.steps = steps;   // each step of the redraw, in ms: the longest is the frame a viewer sees held
  window.__rebuild.total = Math.round(performance.now() - tw); window.__rebuild.fetch = fetched;
}
let reloading = false;
async function reloadMap() {                                       // the 1586 layer changed the town
  if (reloading) return;
  reloading = true;
  try { let n = 0; do { await loadMap(); if (state) await spreadFx(state); } while (mapWant && mapWant !== mapRev && ++n < 3); } finally { reloading = false; }   // a town announced while one was being drawn is drawn after it (it was dropped, and the view stayed a turn behind, or for good once the turns stopped)   // the plumes and the crews move to the new houses, over a few frames
}

async function boot() {
  resize();
  const [vox, bmeta, stg] = await Promise.all([getJSON('/api/spectate/voxels'), getJSON('/static/buildings.json'), getJSON('/api/spectate/stages').catch(() => ({}))]);
  STAGES = Q.get('stages') === '0' ? {} : (stg || {});               // ?stages=0: every house whole, as before
  VOX = vox; B = VOX.scale.block; SPR = (bmeta && bmeta.sprites) || {};
  SHADOW_MODE = Q.get('shadows') || (VOX.light.shadows || {}).redraw || 'once';
  SHADOW_ONCE = SHADOW_MODE !== 'frame';
  renderer.shadowMap.autoUpdate = !SHADOW_ONCE;
  const L = VOX.light;
  scene.background = new THREE.Color(L.sky);
  scene.fog = new THREE.Fog(L.fog, 260, 900);
  sun.color.set(L.sun); hemi.color.set(L.sky); hemi.groundColor.set(L.ambient);
  if (ROOM_Q) { await bootRoom(); return; }                         // the inside of a building: no city, no turns (plan D)
  if (SHEET) {                                                       // the contact sheet: no city, no people, no turns
    TG = null; MAP = sheetMap(SHEET); PLAN = true; SIM_COLS = COLS = MAP.cols; SIM_ROWS = ROWS = MAP.rows; VS = 1;
    buildCity();
    { let a = 1e9, b = 1e9, c = -1e9, d = -1e9;                       // the eye goes as near as the page's pieces allow, so small things are not specks
      for (const q of MAP.placements) { a = Math.min(a, q.c); b = Math.min(b, q.r); c = Math.max(c, q.c + q.w); d = Math.max(d, q.r + q.d); }
      look((a + c) / 2, (b + d) / 2 + 1, Math.max(MAP.placements.size ? 18 : 12, (c - a) * 1.5 + 3, (d - b + 5) * 1.5) * 1.28); }
    renderer.setAnimationLoop(() => { controls.update(); cityGroups(); renderer.render(scene, camera); renderSheetTags(); });   // cityGroups: the mesh is drawn by its groups, and nothing else sets them (the sheet drew only the corners' shade without it)
    document.body.dataset.ready = '1'; document.body.dataset.boxes = String(boxes.length);
    return;
  }
  await loadMap();
  (SHOTS[SHOT] || SHOTS[Q.get('view')] || goPlaza)();
  if (Q.get('at')) { const [c, r, d, ...v] = Q.get('at').split(',').map(Number); if (isFinite(c) && isFinite(r)) look(c, r, d || 40, v.length === 3 && v.every(isFinite) ? new THREE.Vector3(...v).normalize() : null); }   // ?at=column,row,distance[,dx,dy,dz]: the eye on any spot of the map, for a picture of one house; the three last say from where it looks (0,1,-1: from the north)
  if (Q.get('follow') === '1') setFollow(true);
  spawnCrowd(); if (Q.get('notables') !== '0') spawnNotables();     // ?notables=0: without them
  if (bay && Q.get('ship')) for (let k = 0; k < Math.min(2, parseInt(Q.get('ship'), 10) || 0); k++) shipComes(k ? 1 : 4, performance.now(), !!SHOT);   // ?ship=1: a galleon comes in now (?ship=2: and a patache); in a fixed shot, at her berth
  state = await getJSON('/api/spectate/state?since=0');
  applyState(state, true);
  if (!state.turn) await step();                                    // as /spectate: the first turn, so the houses stand
  await renderer.compileAsync(scene, camera).catch(() => {});        // every shader of the scene built before the first frame, side by side; and the sun's shadow's built for a scene with its lights (three draws the shadow before it counts the lights, so at the first frame it built the shadow's shaders as for no light and at the second built them again: 130 to 160 ms; plan C2)
  turnStart = performance.now();
  if (!SHOT) setInterval(pollThoughts, 2000);
  const MOVE = Q.get('move') !== '0', LABELS = Q.get('labels') !== '0';
  if (PERF) {
    const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
    PERF.gpu = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown';
    PERF.canvas = [renderer.domElement.width, renderer.domElement.height]; PERF.people = actors.size; PERF.shadows = SHADOW_MODE;
  }
  let last = performance.now(), frames = 0, fpsAt = last, warmed = false;
  const turnbar = $('turnbar');
  renderer.setAnimationLoop(() => {
    const now = performance.now(), gap = now - last, dt = Math.min(0.1, gap / 1000);
    last = now; frames++;
    if (now - fpsAt > 1000) { fps = Math.round(frames * 1000 / (now - fpsAt)); frames = 0; fpsAt = now; document.body.dataset.fps = fps; if (SHOW_FPS) renderHud(); }
    if (!paused && !stepping && now - turnStart > SPEED * 1000) step();
    if (MOVE) { updateCrowd(now); updateNotables(now); for (const a of actors.values()) moveActor(a, dt, now, now); }
    updateTrades(now, dt, MOVE);                                     // after the walk: the trades' poses win
    if (follow) updateFollow(dt, now);
    updateWeather(dt, now); updateNight(now); updateSun(dt); updateClouds(dt); if (!SHOT) seaU.uSeaT.value = now / 1000; updateMovers(now, (!!SHOT || !FX) && Q.get('wind') !== '1'); updateSplashes(now); updateFx(dt, now); updateBoats(dt, now); updateSalute(now);   // a fixed shot holds ships and trees still, so two pictures can be compared (?wind=1 to see them moved)
    if (MUSIC) Music.setMood({ night: SPEED >= 45 && DAYP > 0.84, busy: Math.min(1, ((state && state.trades) || []).length / 6) });
    if (AMB) Ambience.setMood({ wind: WIND, rain: RAIN, night: DAYP > 0.86, dawn: DAYP < 0.12, ...(FX ? (window.__sound.near = placeNear()) : BOATS_ON ? saluteOnly() : {}), music:MUSIC && Music.state() === 'on' && !Music.resting() });
    easeLight(Math.min(1, dt * 0.8));
    controls.update();
    figViewSet();                                                    // the eye of this frame, before the figures are posed (they are drawn only in it)
    updateAnimals(dt, now, MOVE); updatePeople(); updateBlobs();
    const t1 = PERF ? performance.now() : 0;
    pickShadow();                                                    // the shadow's map for the eye's distance (plan C3)
    cityGroups();                                                    // the parts of the city in view (plan C2)
    renderer.render(scene, camera);
    const t2 = PERF ? performance.now() : 0;
    if (!warmed) { warmed = true; renderer.compileAsync(scene, camera).catch(() => {}); }   // what the first frame made and has not drawn (the smoke's blocks, drawn once there is smoke) built in the background, not in the frame that first draws it (59 to 70 ms)
    if (LABELS) { renderLabels(now, dt); renderCoins(dt); }
    drawSoundMap(now);
    for (const f of frameHooks) f(now);
    if (!BARE) turnbar.style.width = (paused ? 0 : DAYP * 100) + '%';
    if (PERF) {
      PERF.gaps.push(gap); PERF.move += t1 - now; PERF.draw += t2 - t1; PERF.tags += performance.now() - t2; PERF.n++;
      PERF.calls = renderer.info.render.calls; PERF.triangles = renderer.info.render.triangles;
    }
  });
  if (MUSIC) { Music.start(Q.get('vol') === null ? undefined : parseFloat(Q.get('vol'))); if (Q.get('rest') !== null) Music.setRest(parseFloat(Q.get('rest'))); }
  if (AMB) { if (Q.get('sfx') !== null) Ambience.mix({ sfx: parseFloat(Q.get('sfx')) }); if (/^[1-9]$/.test(Q.get('murmur') || '')) Ambience.mix({ murmur: 'murmur_' + Q.get('murmur') });   // ?murmur=N: which market murmur (to choose by ear)
    Ambience.start(Q.get('amb') === null ? ((VOX.weather || {}).sound || {}).volume : parseFloat(Q.get('amb')));   // ?sfx=: the short sounds against the bed, 0..2 (the mixer: vol the music, amb the ambience)
    let was = ''; setInterval(() => { const st = (MUSIC ? Music : Ambience).state(); if (st !== was) { was = st; renderHud(); } }, 500);   // the top line says when the sound waits for a click
    const TRY = (Q.get('try') || '').split(',').filter(Boolean);     // ?try=drum,hammer,cart: each played once, 8 s apart, once the sound has started (to judge them by ear without the console)
    if (TRY.length) { const go = setInterval(() => { if (Ambience.state() !== 'on') return; clearInterval(go); const gap = TRY.some(k => k === 'bell' || k === 'bando' || /_\d+$/.test(k)) ? 17000 : 8000; TRY.forEach((k, i) => setTimeout(() => Ambience.hear(k), 1500 + i * gap)); }, 300); }   // a recording (the bell) rings longer: 17 s apart
  }
  showHelp();
  document.body.dataset.ready = '1';
  document.body.dataset.boxes = String(boxes.length);
}
boot().catch(e => { $('statusText').textContent = 'error: ' + e.message; $('hud').classList.remove('hide'); $('hud').textContent = 'Error: ' + e.message; console.error(e); });
