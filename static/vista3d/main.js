/* Cartagena 1600, the city in blocks: stage 1 of docs/VISTA_3D_PLAN.md.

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
let paused = Q.get('auto') === '0' || !!SHOT;
const PANEL = Q.get('panel') !== '0';
const CROWD = parseInt(Q.get('crowd') || '60', 10);
const SHOW_FPS = Q.get('fps') === '1' || !!SHOT;
// The contact sheet (plan, stage 2.2): sheet=N, or shot=sheetN for tools/voxel/voxel.py, stands one of every kind in
// rows on a bare floor instead of the city, each under its sprite id. No turns are played and nothing is asked of the game.
const SHEET = parseInt(Q.get('sheet') || (/^sheet\d+$/.test(SHOT || '') ? SHOT.slice(5) : '0'), 10) || 0;
// Measuring only (tools/qa/fps3d.mjs, plan section 13); never set on a stream. perf=1 fills window.__perf;
// shadows=frame|once|off, px=<pixel ratio>, labels=0, move=0 and view=<a SHOTS name> each switch one cost off.
const PERF = Q.get('perf') === '1' ? (window.__perf = { gaps: [], move: 0, draw: 0, tags: 0, n: 0 }) : null;

const WALKABLE = new Set([1, 4, 5, 6, 7, 11, 14, 15, 16, 17]);   // as /spectate
const T = { WATER: 0, STREET: 1, BUILDING: 2, WALL: 3 };
const DIRS4 = [[1, 0], [0, 1], [-1, 0], [0, -1]];

let MAP = null, VOX = null, SPR = {}, SIM_COLS = 80, SIM_ROWS = 48, VS = 1, COLS = 80, ROWS = 48, PLAN = false;
let B = 0.25;                                                      // one block, in picture tiles
let walk = null, walkList = [], state = null, lastThoughtId = 0, stepping = false, ended = null, turnStart = 0;
let cityMesh = null, mapRev = null;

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
renderer.shadowMap.type = THREE.PCFSoftShadowMap;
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

function resize() {
  const w = window.innerWidth, h = window.innerHeight;
  renderer.setSize(w, h); camera.aspect = w / h; camera.updateProjectionMatrix();
}
window.addEventListener('resize', resize);

/* ---------------------------------------------------------------- the map */
function tileAt(c, r) {                                            // tile code of a picture tile (as /spectate)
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
function computeWalk() {
  walk = new Uint8Array(COLS * ROWS);
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) walk[r * COLS + c] = WALKABLE.has(tileAt(c, r)) ? 1 : 0;
  for (const p of MAP.placements || []) {                          // a building on a walkable tile blocks it
    if (p.walk) continue;
    for (let j = 0; j < p.d; j++) for (let i = 0; i < p.w; i++) {
      const c = p.c + i, r = p.r + j;
      if (c >= 0 && r >= 0 && c < COLS && r < ROWS) walk[r * COLS + c] = 0;
    }
  }
  walkList = [];
  for (let i = 0; i < walk.length; i++) if (walk[i]) walkList.push(i);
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
   (docs/VISTA_3D_PLAN.md, section 13: the whole boxes were about 20 ms of a 24 ms frame). */
let groundMesh = null;
const GROUND_FLOOR = -0.5;                                         // how far down the map's own edge goes
function buildGround() {
  const G = VOX.ground, tops = new Float32Array(COLS * ROWS), cols = new Array(COLS * ROWS);
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const t = tileAt(c, r), g = G[String(t)] || ['#8f8f8f', 0];
    tops[r * COLS + c] = (t === T.WALL && !MAP.wall_art) ? 6 * B : g[1] * B;   // no wall art: the simulation's wall as raised stone
    cols[r * COLS + c] = g[0];
  }
  const topAt = (c, r) => (c < 0 || r < 0 || c >= COLS || r >= ROWS) ? GROUND_FLOOR : tops[r * COLS + c];
  const pos = [], nor = [], rgb = [], idx = [], col = new THREE.Color();
  let R = 0, Gc = 0, Bc = 0;
  const quad = (ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz, nx, ny, nz) => {   // corners anticlockwise, seen from outside
    const n = pos.length / 3;
    pos.push(ax, ay, az, bx, by, bz, cx, cy, cz, dx, dy, dz);
    for (let k = 0; k < 4; k++) { nor.push(nx, ny, nz); rgb.push(R, Gc, Bc); }
    idx.push(n, n + 1, n + 2, n, n + 2, n + 3);
  };
  for (let r = 0; r < ROWS; r++) for (let c = 0; c < COLS; c++) {
    const y = tops[r * COLS + c];
    col.set(cols[r * COLS + c]).offsetHSL(0, 0, ((hash(c + ':' + r) % 7) - 3) * 0.012);
    R = Math.round(col.r * 255); Gc = Math.round(col.g * 255); Bc = Math.round(col.b * 255);
    quad(c, y, r, c, y, r + 1, c + 1, y, r + 1, c + 1, y, r, 0, 127, 0);
    let n = topAt(c + 1, r); if (n < y) quad(c + 1, y, r, c + 1, y, r + 1, c + 1, n, r + 1, c + 1, n, r, 127, 0, 0);
    n = topAt(c - 1, r); if (n < y) quad(c, y, r + 1, c, y, r, c, n, r, c, n, r + 1, -127, 0, 0);
    n = topAt(c, r + 1); if (n < y) quad(c + 1, y, r + 1, c, y, r + 1, c, n, r + 1, c + 1, n, r + 1, 0, 0, 127);
    n = topAt(c, r - 1); if (n < y) quad(c, y, r, c + 1, y, r, c + 1, n, r, c, n, r, 0, 0, -127);
  }
  if (groundMesh) { scene.remove(groundMesh); groundMesh.geometry.dispose(); groundMesh.material.dispose(); }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(pos), 3));
  g.setAttribute('normal', new THREE.BufferAttribute(new Int8Array(nor), 3, true));
  g.setAttribute('color', new THREE.BufferAttribute(new Uint8Array(rgb), 3, true));
  g.setIndex(new THREE.BufferAttribute(new Uint32Array(idx), 1));
  groundMesh = new THREE.Mesh(g, new THREE.MeshLambertMaterial({ vertexColors: true }));
  groundMesh.castShadow = true; groundMesh.receiveShadow = true;
  scene.add(groundMesh);
}

function buildHouse(p, sp, rule, H) {
  const wall = !!p.wall, e = wall ? 0 : rule.body === 'lime' ? 0.14 : 0.08;   // a house stands in from its plot, so its eaves stay on it
  const x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e;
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
  const K = VOX.kit || {}, spec = kitFor(p.sprite), h = hash(p.sprite + ':' + p.c + ',' + p.r);
  const walls = rule.body === 'lime' && spec.walls && (K.palettes || {})[spec.walls];
  const wallCol = walls ? walls[h % walls.length] : body;
  const alongX = (x1 - x0) >= (z1 - z0), long = alongX ? x1 - x0 : z1 - z0;
  // a lower wing at one end of the long side (kit: 'wing' is the share of such houses that have one)
  let mx0 = x0, mx1 = x1, mz0 = z0, mz1 = z1;
  if (spec.wing && long >= 1.5 && (h >>> 8) % 100 < spec.wing * 100) {
    const cut = snapB(long * 0.36), far = (h >>> 16) & 1, Hw = snapB(H * 0.68);
    let wx0 = x0, wx1 = x1, wz0 = z0, wz1 = z1;
    if (alongX) { if (far) { mx1 = x1 - cut; wx0 = mx1; } else { mx0 = x0 + cut; wx1 = mx0; } }
    else if (far) { mz0 = z0 + cut; wz1 = mz0; } else { mz1 = z1 - cut; wz0 = mz1; }
    // the wing's ridge runs with the house's, and its roof stops at the house wall
    roofed(wx0, wz0, wx1, wz1, Hw, rule.roof, wallCol, jit - 0.02, spec.scorched, { along: alongX, flush: alongX ? (far ? 'x0' : 'x1') : (far ? 'z1' : 'z0') });
  }
  const Hb = roofed(mx0, mz0, mx1, mz1, H, rule.roof, wallCol, jit, spec.scorched, { along: alongX });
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
  const win = (x, y) => { front(x - B * 0.75, y - B * 0.25, x + B * 0.75, y + B * 1.75, frameCol, 0.02); front(x - B * 0.5, y, x + B * 0.5, y + B * 1.5, W.opening || '#3a2a1c', 0.04); };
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
  const alongX = opt.along == null ? (x1 - x0) >= (z1 - z0) : opt.along, o = roof === 'thatch' ? B : B * 0.5;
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
    const y0 = Hb + i * B, y1 = y0 + B, k = i * cut, tone = jit - (i % 2 ? 0.045 : 0) - i * 0.008;
    if (alongX) box(x0 - ox0, y0, z0 - o + k, x1 + ox1, y1, z1 + o - k, roofCol, tone);
    else box(x0 - o + k, y0, z0 - oz0, x1 + o - k, y1, z1 + oz1, roofCol, tone);
  }
  return Hb;
}
function buildShip(p, H) {
  const S = VOX.ships, alongX = p.w >= p.d;
  const x0 = p.c + 0.1, x1 = p.c + p.w - 0.1, z0 = p.r + 0.1, z1 = p.r + p.d - 0.1, cx = (x0 + x1) / 2, cz = (z0 + z1) / 2;
  if (alongX) { box(x0, -0.3, cz - 0.45, x1, 0.25, cz + 0.45, S.hull); box(x0 + 0.2, 0.25, cz - 0.35, x1 - 0.2, 0.32, cz + 0.35, S.deck); }
  else { box(cx - 0.45, -0.3, z0, cx + 0.45, 0.25, z1, S.hull); box(cx - 0.35, 0.25, z0 + 0.2, cx + 0.35, 0.32, z1 - 0.2, S.deck); }
  const mh = Math.max(1, H * 0.85);
  box(cx - 0.06, 0.3, cz - 0.06, cx + 0.06, mh, cz + 0.06, S.mast);
  if (alongX) box(cx - 0.05, mh * 0.35, cz - 0.6, cx + 0.05, mh * 0.85, cz + 0.6, S.sail);
  else box(cx - 0.6, mh * 0.35, cz - 0.05, cx + 0.6, mh * 0.85, cz + 0.05, S.sail);
}
function buildProp(p, sp, H) {
  const cx = p.c + p.w / 2, cz = p.r + p.d / 2, id = p.sprite, Tr = VOX.trees;
  if (id === 'palma' || id === 'ceiba') {
    box(cx - 0.08, 0, cz - 0.08, cx + 0.08, H * 0.75, cz + 0.08, Tr.trunk);
    const w = id === 'ceiba' ? 0.9 : 0.55;
    box(cx - w, H * 0.65, cz - w, cx + w, H * 0.65 + (id === 'ceiba' ? 0.7 : 0.3), cz + w, Tr.leaves, 0.02);
    return;
  }
  if (id === 'arbusto') { box(cx - 0.3, 0, cz - 0.3, cx + 0.3, 0.5, cz + 0.3, Tr.leaves); return; }
  const w = Math.min(0.35, p.w / 2 - 0.1), d = Math.min(0.35, p.d / 2 - 0.1);
  box(cx - w, 0, cz - d, cx + w, Math.min(H, 0.6), cz + d, '#8a6a44', ((hash(id) % 5) - 2) * 0.03);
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
function buildWell(p, H) {                                          // a stone ring of water under a beam on two posts
  const P = VOX.props.well, cx = p.c + p.w / 2, cz = p.r + p.d / 2, r = Math.max(1.5 * B, Math.min(p.w, p.d) / 2 - B), t = B * 0.5, rim = (P.rim_blocks || 2) * B;
  box(cx - r, 0, cz - r, cx + r, rim, cz - r + t, P.stone); box(cx - r, 0, cz + r - t, cx + r, rim, cz + r, P.stone);
  box(cx - r, 0, cz - r + t, cx - r + t, rim, cz + r - t, P.stone, -0.02); box(cx + r - t, 0, cz - r + t, cx + r, rim, cz + r - t, P.stone, -0.02);
  box(cx - r + t, 0, cz - r + t, cx + r - t, rim - B * 0.5, cz + r - t, P.water);
  const top = Math.max(rim + 2 * B, clampH(H, P));
  box(cx - r - t, 0, cz - t / 2, cx - r, top, cz + t / 2, P.wood); box(cx + r, 0, cz - t / 2, cx + r + t, top, cz + t / 2, P.wood);
  box(cx - r - t, top, cz - t / 2, cx + r + t, top + t, cz + t / 2, P.wood, -0.03);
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
function buildShed(p, H, rule) {                                    // a roof on posts: the drying shed, the arcades, the market hall
  const P = VOX.props.shed, e = 0.1;
  roofed(p.c + e, p.r + e, p.c + p.w - e, p.r + p.d - e, H, rule.roof || 'tile', P.post, 0, false, { open: true });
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
function buildRuin(p, H, rule) {
  const P = VOX.props.ruin, e = 0.1, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e, t = (P.wall_blocks || 1) * B;
  const key = p.sprite + ':' + p.c + ',' + p.r, top = snapB(H * 0.8), col = rule.body || '#8f8676';
  box(x0, 0, z0, x1, B * 0.25, z1, P.floor);                        // the burnt floor
  const tall = hash(key) % 4;                                       // the one corner that still stands to its height
  ring(x0, z0, x1, z1, t, 2 * B, (k, s, i, n) => {
    const h = hash(key + '#' + k) % 8, corner = (i === 0 || i === n - 1);
    if (s === 0 && i === (n >> 1)) return 0;                        // where the door was
    if (s === tall && i === 0) return top;
    if (h === 0) return 0;                                          // fallen away
    return snapB(top * (corner ? 0.7 : [0.15, 0.25, 0.25, 0.4, 0.4, 0.55, 0.7, 0.3][h]));
  }).run(col, (q, h) => ((hash(key + 'j' + q) % 5) - 2) * 0.02 - (h >= top * 0.55 ? 0.05 : 0));
  // soot on the tallest corner, a fallen beam, and stones inside and at the foot
  const cxs = [x0, x1 - t, x0, x0][tall], czs = [z1 - t, z0, z0, z0 + t][tall];
  box(cxs, top, czs, cxs + t, top + B * 0.5, czs + t, P.soot);
  if (x1 - x0 > 6 * B) box(x0 + 2 * B, B * 0.25, (z0 + z1) / 2, x1 - 2 * B, B * 0.75, (z0 + z1) / 2 + B * 0.5, P.beam);
  strew(x0 + t, z0 + t, x1 - t, z1 - t, Math.round(p.w * p.d * 2.5), P.rubble, key);
  strew(p.c, z1, p.c + p.w, p.r + p.d, Math.round(p.w * 1.5), P.rubble, key + 'f');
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
function buildStack(p) {
  const P = VOX.props.stack, e = 0.15, alongX = p.w >= p.d, x0 = p.c + e, x1 = p.c + p.w - e, z0 = p.r + e, z1 = p.r + p.d - e;
  const mx = (x0 + x1) / 2, mz = (z0 + z1) / 2, g = B * 0.5;
  if (alongX) { stack(x0, z0, mx - g, z1, P, false); stack(mx + g, z0, x1, z1, P, true); } else { stack(x0, z0, x1, mz - g, P, false); stack(x0, mz + g, x1, z1, P, true); }
}
function buildRubble(p) {
  const P = VOX.props.rubble, e = 0.08, solar = p.sprite.startsWith('solar');
  box(p.c + e, 0, p.r + e, p.c + p.w - e, B * 0.25, p.r + p.d - e, P.ground);
  strew(p.c + e, p.r + e, p.c + p.w - e, p.r + p.d - e, Math.round(p.w * p.d * (solar ? 1.5 : 7)), P.stone, p.sprite + p.c + ',' + p.r);
}
function buildWorks(p, H, rule) {
  const P = VOX.props.works, e = 0.1, alongX = p.w >= p.d, t = (P.wall_blocks || 1) * B, col = rule.body || '#d8ccb0';
  box(p.c + e, 0, p.r + e, p.c + p.w - e, B * 0.25, p.r + p.d - e, P.ground);   // the trodden plot
  // the walls stand back on one side to leave room for the scaffold, and at the back for the stacks
  const sc = 2 * B, x0 = p.c + e + (alongX ? 0 : sc), x1 = p.c + p.w - e, z0 = p.r + e + (alongX ? sc : 0), z1 = p.r + p.d - e - 3 * B;
  const top = Math.max(3 * B, snapB(H * (P.rise || 0.55)));
  ring(x0, z0, x1, z1, t, 2 * B, (k, s, i, n) => {
    if (s === 0 && i === (n >> 1)) return 0;                        // the doorway
    return s >= 2 ? top : top - B;                                  // the back two walls are one course ahead of the front
  }).run(col, q => (q % 2) * 0.015);
  if (alongX) scaffold(x0, p.r + e, x1, z0, top, P); else scaffold(p.c + e, z0, x0, z1, top, P);
  const w = Math.min(4 * B, (x1 - (p.c + e)) / 2 - B * 0.5);        // stone and timber on the street side
  stack(p.c + e, z1 + B * 0.75, p.c + e + w, p.r + p.d - e, P, false);
  stack(x1 - w, z1 + B * 0.75, x1, p.r + p.d - e, P, true);
}
const SHAPES = { fountain: buildFountain, lantern: buildLantern, column: buildColumn, well: buildWell, cross: buildCross, fence: buildFence, vats: buildVats, shed: buildShed, ruin: buildRuin, works: buildWorks, rubble: buildRubble, stack: buildStack, scaffold: buildScaffold };  // voxels.json kinds.rules -> 'shape'
function buildPlacements() {
  for (const p of MAP.placements || []) {
    const sp = SPR[p.sprite];
    if (!sp || sp.kind === 'people') continue;
    const H = heightOf(p, sp);
    const shape = SHAPES[ruleFor(p.sprite).shape];
    if (shape) shape(p, H, ruleFor(p.sprite));
    else if (p.ship || sp.kind === 'ships') buildShip(p, H);
    else if (/objects/.test(sp.kind || '') && !/^(andamio|boqueron|galera|trinchera|escombros|solar|pozo_grande|catedral_obra|empalizada)/.test(p.sprite)) buildProp(p, sp, H);
    else buildHouse(p, sp, ruleFor(p.sprite), H);
  }
}
function buildCity() {
  boxes.length = 0;
  buildGround();
  buildPlacements();
  if (cityMesh) { scene.remove(cityMesh); cityMesh.geometry.dispose(); cityMesh.material.dispose(); }
  const geo = new THREE.BoxGeometry(1, 1, 1);
  const mat = new THREE.MeshLambertMaterial({ vertexColors: false });
  cityMesh = new THREE.InstancedMesh(geo, mat, boxes.length);
  const m = new THREE.Matrix4(), col = new THREE.Color();
  boxes.forEach((b, i) => {
    const [x0, y0, z0, x1, y1, z1, c, jit] = b;
    m.makeScale(Math.max(1e-3, x1 - x0), Math.max(1e-3, y1 - y0), Math.max(1e-3, z1 - z0));
    m.setPosition((x0 + x1) / 2, (y0 + y1) / 2, (z0 + z1) / 2);
    cityMesh.setMatrixAt(i, m);
    col.set(c); if (jit) col.offsetHSL(0, 0, jit);
    cityMesh.setColorAt(i, col);
  });
  cityMesh.castShadow = true; cityMesh.receiveShadow = true;
  scene.add(cityMesh);
  // the sea beyond the map, a block under the street
  if (!scene.getObjectByName('sea')) {
    const sea = new THREE.Mesh(new THREE.PlaneGeometry(4000, 4000), new THREE.MeshLambertMaterial({ color: (VOX.ground['0'] || ['#2f7fa8'])[0] }));
    sea.name = 'sea'; sea.rotation.x = -Math.PI / 2; sea.position.set(COLS / 2, -B - 0.01, ROWS / 2); sea.receiveShadow = true;
    scene.add(sea);
  }
  const span = Math.max(COLS, ROWS);
  sun.position.set(COLS / 2 + span * 0.35, span * 0.9, ROWS / 2 + span * 0.6);
  sun.target.position.set(COLS / 2, 0, ROWS / 2);
  sun.castShadow = SHADOW_MODE !== 'off';
  sun.shadow.mapSize.set(4096, 4096);
  const sc = sun.shadow.camera; sc.left = -span * 0.75; sc.right = span * 0.75; sc.top = span * 0.75; sc.bottom = -span * 0.75;
  sc.near = 1; sc.far = span * 3; sc.updateProjectionMatrix();
  sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.03;
  renderer.shadowMap.needsUpdate = true;                           // with 'redraw: once', the only time the city's shadow is drawn
}

/* ---------------------------------------------------------------- box people (ruling V18) */
/* A person is a small tree of joints, kept out of the scene; the boxes hanging from it are all drawn as one instanced
   mesh, one draw call for everybody (plan section 13: one mesh a box was about 900 draw calls with the city in view). */
let partsOut = null, peopleMesh = null, peopleDirty = true;
const pMat = new THREE.Matrix4(), pCol = new THREE.Color();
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
      peopleMesh = new THREE.InstancedMesh(g, new THREE.MeshLambertMaterial(), Math.max(1024, n * 2));
      peopleMesh.frustumCulled = false; peopleMesh.castShadow = !SHADOW_ONCE;
      scene.add(peopleMesh);
    }
    let i = 0; for (const a of actors.values()) for (const p of a.g.userData.parts) peopleMesh.setColorAt(i++, pCol.set(p.userData.colour));
    peopleMesh.count = n; if (peopleMesh.instanceColor) peopleMesh.instanceColor.needsUpdate = true;
    peopleDirty = false;
  }
  let i = 0;
  for (const a of actors.values()) {
    a.g.updateMatrixWorld(true);
    for (const p of a.g.userData.parts) peopleMesh.setMatrixAt(i++, pMat.copy(p.matrixWorld).scale(p.userData.size));
  }
  peopleMesh.instanceMatrix.needsUpdate = true;
}

function makePerson(kind, name) {
  const P = VOX.people, cols = P[kind] || P.default, skin = P.skin[hash(name) % P.skin.length];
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
  if (cols[2]) { g.add(part(0.34 * h, 0.03 * h, 0.32 * h, cols[2], top + headH + 0.03 * h)); g.add(part(0.2 * h, 0.08 * h, 0.19 * h, cols[2], top + headH + 0.11 * h)); }
  g.userData = { hipL, hipR, shL, shR, parts, top: top + headH + 0.12 * h };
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
  for (const a of actors.values()) { blobM.makeTranslation(a.x, 0.02, a.z); blobs.setMatrixAt(i++, blobM); }
  blobs.count = i; blobs.instanceMatrix.needsUpdate = true;
}
function makeActor(name, kind, at, house) {
  const g = makePerson(kind, name);
  const a = { name, kind, g, x: at[0] + 0.5, z: at[1] + 0.5, path: [], plan: [], wait: 0, salt: hash(name), house,
              speed: house ? 2.2 : 1.1, moving: 0, tag: null, bubble: null, bubbleUntil: 0 };
  g.position.set(a.x, 0, a.z);
  peopleDirty = true;
  if (house) {
    a.tag = document.createElement('div'); a.tag.className = 'tag'; a.tag.textContent = name; $('labels').appendChild(a.tag);
  }
  actors.set(name, a);
  return a;
}
function spawnCrowd() {
  for (let i = 0; i < CROWD && walkList.length; i++) {
    const kinds = ['vecino', 'campesino', 'artesano', 'vecino', 'mercader'];
    const idx = walkList[(rand() * walkList.length) | 0];
    makeActor('·' + i, kinds[i % kinds.length], [idx % COLS, (idx / COLS) | 0], false);
  }
}
function wander(a, now) {                                          // the crowd: a short walk to somewhere near
  for (let k = 0; k < 12; k++) {
    const idx = walkList[(rand() * walkList.length) | 0], c = idx % COLS, r = (idx / COLS) | 0;
    if (Math.abs(c - a.x) + Math.abs(r - a.z) > 24) continue;
    a.path = findPath([Math.floor(a.x), Math.floor(a.z)], [c, r], a.salt);
    break;
  }
  a.wait = now + 2000 + rand() * 6000;
}

function applyState(s, first) {
  state = s;
  if (s.map_rev && s.map_rev !== mapRev) { reloadMap(); }
  const now = performance.now();
  for (const ag of s.agents || []) {
    let a = actors.get(ag.name);
    const home = vis(ag.home, hash(ag.name)), target = vis(ag.target, hash(ag.name + s.turn));
    if (!a) a = makeActor(ag.name, ag.kind, home, true);
    a.home = home; a.errand = ag.errand; a.doing = ag.doing; a.plan = [];
    if (first) continue;
    if (ag.errand !== 'work' && ag.errand !== 'home') {
      a.plan.push({ to: target, dwell: SPEED * 180 + rand() * 1500 });
      a.plan.push({ to: home, dwell: 0 });
      a.wait = now + rand() * SPEED * 120;
    } else a.plan.push({ to: home, dwell: 0 });
  }
  if (!actors.has('El Gobernador') && s.palace) makeActor('El Gobernador', 'gobernador', vis(s.palace, 1), true);
  renderHud();
  takeThoughts(s.thoughts);
}
function takeThoughts(list) {
  for (const t of list || []) {
    if (t.id <= lastThoughtId) continue;
    lastThoughtId = t.id;
    const a = actors.get(t.name);
    if (!a || !t.voice) continue;
    if (!a.bubble) { a.bubble = document.createElement('div'); a.bubble.className = 'bubble'; $('labels').appendChild(a.bubble); }
    a.bubble.textContent = '«' + t.voice + '»';
    a.bubbleUntil = performance.now() + 9000;
  }
}

function moveActor(a, dt, now, t) {
  if (!a.path.length && now >= a.wait) {
    if (a.plan.length) {
      const next = a.plan.shift();
      a.path = findPath([Math.floor(a.x), Math.floor(a.z)], next.to, a.salt);
      a.arriveDwell = next.dwell;
    } else if (!a.house) wander(a, now);
  }
  let moving = false;
  if (a.path.length) {
    const [c, r] = a.path[0], tx = c + 0.5, tz = r + 0.5, dx = tx - a.x, dz = tz - a.z, dist = Math.hypot(dx, dz);
    const step = a.speed * dt;
    if (dist <= step) {
      a.x = tx; a.z = tz; a.path.shift();
      if (!a.path.length && a.arriveDwell) { a.wait = now + a.arriveDwell; a.arriveDwell = 0; }
    } else { a.x += dx / dist * step; a.z += dz / dist * step; }
    if (dist > 1e-4) a.g.rotation.y = Math.atan2(dx, dz);
    moving = true;
  }
  a.moving += ((moving ? 1 : 0) - a.moving) * Math.min(1, dt * 8);
  const sw = Math.sin(t * 0.009 * a.speed * 3 + a.salt) * 0.7 * a.moving, U = a.g.userData;
  U.hipL.rotation.x = sw; U.hipR.rotation.x = -sw; U.shL.rotation.x = -sw * 0.8; U.shR.rotation.x = sw * 0.8;
  a.g.position.set(a.x, Math.abs(sw) * 0.03, a.z);
}

/* ---------------------------------------------------------------- labels, HUD */
const v3 = new THREE.Vector3();
function place(el, a, lift) {
  v3.set(a.x, a.g.userData.top + lift, a.z).project(camera);
  if (v3.z > 1 || Math.abs(v3.x) > 1.1 || Math.abs(v3.y) > 1.1) { el.classList.add('hide'); return; }
  el.classList.remove('hide');
  el.style.left = ((v3.x + 1) / 2 * window.innerWidth) + 'px';
  el.style.top = ((1 - v3.y) / 2 * window.innerHeight) + 'px';
}
function renderLabels(now) {
  const near = camera.position.distanceTo(controls.target) < 90;
  for (const a of actors.values()) {                               // a name shows only near the eye: no tags through walls
    const close = near && Math.hypot(a.x - camera.position.x, a.z - camera.position.z) < 28;
    if (a.tag) { if (close) place(a.tag, a, 0.15); else a.tag.classList.add('hide'); }
    if (a.bubble) { if (now < a.bubbleUntil) place(a.bubble, a, 0.45); else a.bubble.classList.add('hide'); }
  }
}
let fps = 0;
function renderHud() {
  if (!PANEL) { $('hud').classList.add('hide'); $('help').classList.add('hide'); return; }
  const s = state || {}, c = s.city || {};
  $('hud').innerHTML = 'Cartagena ' + esc(s.year || 1600) + ' · <b>Turno ' + esc(s.turn || 0) + '</b> · ' +
    'población ' + esc(c.population || 0) + ' · casas ' + esc(c.houses || 0) +
    (paused ? ' · <b>pausa</b>' : '') + (ended ? ' · ' + esc(ended) : '') + (SHOW_FPS ? ' · ' + fps + ' fps' : '');
}

/* ---------------------------------------------------------------- turns */
async function step() {
  if (stepping || ended) return;
  stepping = true;
  try {
    const s = await getJSON('/api/spectate/step?since=' + lastThoughtId, { method: 'POST' });
    if (s.ended) { ended = s.error || 'partida terminada'; paused = true; }
    else if (!s.error) applyState(s, false);
  } catch (e) { /* the server is away; try again next turn */ }
  stepping = false;
  turnStart = performance.now();
}
async function pollThoughts() {
  try { const d = await getJSON('/api/spectate/thoughts?since=' + lastThoughtId); takeThoughts(d.thoughts); } catch (e) { /* away */ }
}

/* ---------------------------------------------------------------- camera */
const VIEW_DIR = new THREE.Vector3(1, 1.15, 1).normalize();        // the isometric eye: high column, high row
/* The contact sheet's own small map: every sprite id that is not a person, in the order of kinds.rules so like stands
   by like; an ordinary house three times, since its colour and its wing go by its place. Pages of SHEET_W by SHEET_D tiles. */
const SHEET_W = 46, SHEET_D = 30, sheetTags = [];
function sheetMap(page) {
  const rules = (VOX.kinds && VOX.kinds.rules) || [], order = id => { const k = rules.indexOf(ruleFor(id)); return k < 0 ? rules.length : k; };
  const ids = Object.keys(SPR).filter(id => SPR[id].kind !== 'people').sort((a, b) => order(a) - order(b) || (a < b ? -1 : 1));
  const pages = [[]];
  let x = 2, z = 2, rowD = 0;
  for (const id of ids) {
    const fp = SPR[id].footprint || [1, 1], w = Math.max(1, fp[0]), d = Math.max(1, fp[1]);
    const house = ruleFor(id).body === 'lime' && SPR[id].kind === 'buildings', n = house ? 3 : 1, span = n * (w + 1) + 1;
    if (x + span > SHEET_W - 1) { x = 2; z += rowD + 4; rowD = 0; }
    if (z + d > SHEET_D - 2) { pages.push([]); x = 2; z = 2; rowD = 0; }
    for (let k = 0; k < n; k++) pages[pages.length - 1].push({ sprite: id, c: x + k * (w + 1), r: z, w, d, tag: k === 0 ? id : '' });
    x += span + 2; rowD = Math.max(rowD, d);
  }
  const mine = pages[Math.min(pages.length, Math.max(1, page)) - 1];
  document.body.dataset.sheetPages = String(pages.length);
  for (const t of sheetTags) t.el.remove();
  sheetTags.length = 0;
  for (const p of mine) if (p.tag) {
    const el = document.createElement('div'); el.className = 'tag'; el.textContent = p.tag; $('labels').appendChild(el);
    sheetTags.push({ el, x: p.c + (ruleFor(p.sprite).body === 'lime' && SPR[p.sprite].kind === 'buildings' ? 1.5 * (p.w + 1) - 0.5 : p.w / 2) + 1, z: p.r + p.d + 1 });
  }
  $('hud').innerHTML = 'Vista 3D · <b>hoja de contacto ' + Math.min(pages.length, Math.max(1, page)) + ' de ' + pages.length + '</b> · ' + mine.filter(p => p.tag).length + ' piezas';
  return { kind: 'plan', cols: SHEET_W, rows: SHEET_D, vs: 1, tiles: new Array(SHEET_W * SHEET_D).fill(T.STREET), placements: mine };
}
function renderSheetTags() {
  for (const t of sheetTags) {
    v3.set(t.x, 0, t.z).project(camera);
    t.el.style.left = ((v3.x + 1) / 2 * window.innerWidth) + 'px'; t.el.style.top = ((1 - v3.y) / 2 * window.innerHeight + 14) + 'px';
  }
}
function look(c, r, dist) {
  controls.target.set(c, 0, r);
  camera.position.copy(controls.target).addScaledVector(VIEW_DIR, dist);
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
  street: () => { goPlaza(); controls.target.y = 0; camera.position.set(controls.target.x + 7, 2.2, controls.target.z + 9); controls.update(); },
};

window.addEventListener('keydown', e => {
  if (e.key === ' ') { paused = !paused; renderHud(); e.preventDefault(); }
  else if (e.key === 'ArrowRight') step();
  else if (e.key === 'f') fitAll();
  else if (e.key === '0') goPlaza();
  else if (e.key === '+' || e.key === '=') SPEED = Math.max(3, SPEED - 1);
  else if (e.key === '-') SPEED = Math.min(60, SPEED + 1);
});

/* ---------------------------------------------------------------- boot */
async function loadMap() {
  MAP = await getJSON('/api/spectate/map');
  PLAN = MAP.kind === 'plan';
  SIM_COLS = MAP.cols; SIM_ROWS = MAP.rows; VS = MAP.vs || 1;
  COLS = SIM_COLS * VS; ROWS = SIM_ROWS * VS;
  mapRev = MAP.rev || null;
  computeWalk();
  buildCity();
}
let reloading = false;
async function reloadMap() {                                       // the 1586 layer changed the town
  if (reloading) return;
  reloading = true;
  try { await loadMap(); } finally { reloading = false; }
}

async function boot() {
  resize();
  const [vox, bmeta] = await Promise.all([getJSON('/api/spectate/voxels'), getJSON('/static/buildings.json')]);
  VOX = vox; B = VOX.scale.block; SPR = (bmeta && bmeta.sprites) || {};
  SHADOW_MODE = Q.get('shadows') || (VOX.light.shadows || {}).redraw || 'once';
  SHADOW_ONCE = SHADOW_MODE !== 'frame';
  renderer.shadowMap.autoUpdate = !SHADOW_ONCE;
  const L = VOX.light;
  scene.background = new THREE.Color(L.sky);
  scene.fog = new THREE.Fog(L.fog, 260, 900);
  sun.color.set(L.sun); hemi.color.set(L.sky); hemi.groundColor.set(L.ambient);
  if (SHEET) {                                                       // the contact sheet: no city, no people, no turns
    MAP = sheetMap(SHEET); PLAN = true; SIM_COLS = COLS = SHEET_W; SIM_ROWS = ROWS = SHEET_D; VS = 1;
    buildCity();
    look(SHEET_W / 2, SHEET_D / 2, SHEET_W * 1.28);
    renderer.setAnimationLoop(() => { controls.update(); renderer.render(scene, camera); renderSheetTags(); });
    document.body.dataset.ready = '1'; document.body.dataset.boxes = String(boxes.length);
    return;
  }
  await loadMap();
  (SHOTS[SHOT] || SHOTS[Q.get('view')] || goPlaza)();
  spawnCrowd();
  state = await getJSON('/api/spectate/state?since=0');
  applyState(state, true);
  if (!state.turn) await step();                                    // as /spectate: the first turn, so the houses stand
  turnStart = performance.now();
  if (!SHOT) setInterval(pollThoughts, 2000);
  const MOVE = Q.get('move') !== '0', LABELS = Q.get('labels') !== '0';
  if (PERF) {
    const gl = renderer.getContext(), ext = gl.getExtension('WEBGL_debug_renderer_info');
    PERF.gpu = ext ? gl.getParameter(ext.UNMASKED_RENDERER_WEBGL) : 'unknown';
    PERF.canvas = [renderer.domElement.width, renderer.domElement.height]; PERF.people = actors.size; PERF.shadows = SHADOW_MODE;
  }
  let last = performance.now(), frames = 0, fpsAt = last;
  renderer.setAnimationLoop(() => {
    const now = performance.now(), gap = now - last, dt = Math.min(0.1, gap / 1000);
    last = now; frames++;
    if (now - fpsAt > 1000) { fps = Math.round(frames * 1000 / (now - fpsAt)); frames = 0; fpsAt = now; document.body.dataset.fps = fps; if (SHOW_FPS) renderHud(); }
    if (!paused && !stepping && now - turnStart > SPEED * 1000) step();
    if (MOVE) for (const a of actors.values()) moveActor(a, dt, now, now);
    updatePeople(); updateBlobs();
    const t1 = PERF ? performance.now() : 0;
    controls.update();
    renderer.render(scene, camera);
    const t2 = PERF ? performance.now() : 0;
    if (LABELS) renderLabels(now);
    if (PERF) {
      PERF.gaps.push(gap); PERF.move += t1 - now; PERF.draw += t2 - t1; PERF.tags += performance.now() - t2; PERF.n++;
      PERF.calls = renderer.info.render.calls; PERF.triangles = renderer.info.render.triangles;
    }
  });
  document.body.dataset.ready = '1';
  document.body.dataset.boxes = String(boxes.length);
}
boot().catch(e => { $('hud').textContent = 'Error: ' + e.message; console.error(e); });
