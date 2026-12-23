/* Cartagena 1600 — the sound of the town between the songs: the wind, the sea, and now and then the town itself.

   One thing at a time, so nothing is cluttered (Daniel 2026-12-07: "don't clutter ... use wind and wave sounds to
   separate tracks").  While a song plays (static/music.js) the wind and the sea fall almost silent and nothing else
   sounds.  Between songs the wind (louder with the same wind that bends the trees) and the waves breaking on the
   wall's foot carry the gap, and now and then ONE short sound from static/sfx/: a gull, a street cry, a rooster at
   dawn, a donkey; never two at once.  Sources and licences: static/sfx/SOURCES.md.
   Sparse by rule (docs/view/FX_PLAN.md).  Every sound is scheduled on the audio clock a few seconds ahead; a timer
   only looks whether one is due (studio log, 2026-12-02).

   The page calls:
     Ambience.start(vol)                 begin (browsers allow sound only after a click or key; OBS needs none)
     Ambience.toggle()                   mute / unmute
     Ambience.mix({sfx, murmur})         the short sounds' level against the bed, 0..2 (1: as made; the page's ?sfx=);
                                         murmur: which recording the market's murmur plays (a file in static/sfx)
     Ambience.setMood({wind, rain, night, dawn, music, harbour, market, harbourPan, marketPan, salute, salutePan})
                                         wind, rain 0..1; night/dawn: true/false; music: a song is playing;
                                         harbour, market: how near the camera is to each, 0..1 (left out with fx=0);
                                         harbourPan, marketPan: on which side of the picture each lies, -1..1;
                                         salute, salutePan: the same for the ship that fires the salute (the 3D
                                         page's, 2026-12-17); null or left out: the salute is the harbour's
                                         places: {cart, works, crier, dogs: [near 0..1, pan -1..1, busy]}, the 3D
                                         page's moving places (VISTA_PLAN E, 2026-12-21); the sounds that belong to
                                         them are heard only near them, and never on a page that gives none
     Ambience.crier()                    the town crier is about to read: his drummer's roll, in the next quiet
                                         (never over a song or a salute; dropped if no quiet comes within CRIER_WAIT s)
     Ambience.salute()                   a ship come home fires its guns (in the next quiet, never over a song; no short
                                         sound starts while it waits); Ambience.salute(false) withdraws one not yet fired
     Ambience.onSound = fn(kind, inSeconds, length, place)   set by the page: told of each short sound (its sound map)
     Ambience.state()                    'off' | 'waiting' | 'on' | 'muted'
   For checks: Ambience.hear('salute' | 'creak' | 'hammer' | 'cart' | 'drum' | 'bando' | a file such as 'dog_1') plays one now; Ambience.look() shows the mood and what is due.
*/
(function () {
  'use strict';
  let sfxLevel = 1, murmurName = 'murmur_1', murmurSrc = null, murmurLP = null, murmurGain = null, lastMurmur = -1, ctx = null, master = null, seaGain = null, waveBus = null, fxBus = null, windGain = null, windBand = null, rainGain = null, bed = null, dip = null, lastWind = -1, lastRain = 0, timer = null, muted = false, volume = 0.6;
  const mood = { night: false, dawn: false, music: false, harbour: 0, market: 0, salute: null, salutePan: null, places: {} };
  const placeOf = (m, k) => (m.places[k] || [0, 0, false]);       // a moving place the page reports: [near, pan, busy]

  // Levels raised about 5 dB on 2026-12-15: measured live in the laptop band they sat 5-12 dB under the songs.
  // One-shot sounds: files, how often (seconds between, a range), how loud, how long a piece of the file to play
  // (null: the whole file), and when they may sound.
  // Sound by place (FX plan stage 3): `near` says which place a sound belongs to.  Near it, the sound comes up to
  // twice as often and a little louder; away from it, half as often and quieter.  The rigging's creak is heard only
  // near the harbour, and is made in code (`synth`), like the sea.
  const KINDS = {
    gull:    { files: ['gulls_laughing_1', 'gulls_laughing_2', 'gull_1', 'gull_2', 'gull_herring'], every: [20, 50], gain: 0.58, piece: [3, 7], when: m => !m.night, near: 'harbour' },
    cry:     { files: ['cry_1', 'cry_2', 'cry_3', 'cry_4', 'cry_5'], every: [40, 110], gain: 0.75, piece: null, when: m => !m.night, near: 'market' },
    creak:   { files: [], synth: creak, plan: creakPlan, every: [18, 45], gain: 0.9, piece: null, when: m => m.harbour > 0.25, near: 'harbour' },
    rooster: { files: ['rooster_1', 'rooster_2'], every: [20, 50], gain: 0.4, piece: null, when: m => m.dawn },
    donkey:  { files: ['donkey'], every: [150, 400], gain: 0.29, piece: null, when: m => !m.night },
    // The 3D page's moving places (VISTA_PLAN E): heard only near them, so a page that reports none never plays them.
    hammer:  { files: [], synth: hammer, plan: hammerPlan, every: [12, 30], gain: 1.1, piece: null, when: m => !m.night && placeOf(m, 'works')[0] > 0.3 && placeOf(m, 'works')[2], near: 'works' },
    cart:    { files: [], synth: cartRoll, plan: cartPlan, every: [14, 35], gain: 1.2, piece: null, when: m => !m.night && placeOf(m, 'cart')[0] > 0.3 && placeOf(m, 'cart')[2], near: 'cart' },
    // The cathedral's bell (Daniel, 2026-12-21: "only missing some church bells for the cathedral"; of three, "keep bell_2":
    // Cologne cathedral's great bell, static/sfx/SOURCES.md): a recording, played
    // from its start so the first strike is whole ('head'); heard across the town, louder and from its side near the
    // cathedral; only on a page that says where the cathedral is (the 3D view).  The bell made in code was dropped on
    // 2026-12-07 ("it did not sound right").
    bell:    { files: ['bell'], every: [80, 200], gain: 1.5, piece: [10, 15], head: true, when: m => !m.night && !!m.places.cathedral, near: 'cathedral' },
    // A dog's bark, from the nearest dog ('dogs'), by day and only near one: made with SJinn (VISTA_PLAN E, 2026-12-22;
    // none in the public domain was fit), cut into a burst of four and a pair.
    dog:     { files: ['dog_1', 'dog_2'], every: [30, 80], gain: 0.8, piece: null, when: m => !m.night && placeOf(m, 'dogs')[0] > 0.3, near: 'dogs' },
  };
  const PLACES = ['cart', 'works', 'crier', 'dogs', 'cathedral'];
  const bufs = {}, nextAt = {};
  const GAP = 8;                                             // seconds of quiet kept round each short sound
  let quietUntil = 0;
  // A salute waits for a quiet clear of songs (up to SALUTE_WAIT s) rather than being dropped, and comes at most once
  // every SALUTE_EVERY s, so a ship coming in most turns does not take every quiet from the gulls (Daniel, 2026-12-14).
  const SALUTE_WAIT = 180, SALUTE_EVERY = 150, SALUTE_LEN = 3 * 2.6 + 3.4;
  let saluteAsk = -1, lastSalute = -1e9;
  const CRIER_WAIT = 25, CRIER_EVERY = 60;                   // the crier's drum: within 25 s of his asking, or not at all; at most once a minute
  let crierAsk = -1, lastCrier = -1e9;
  const rand = (a, b) => a + Math.random() * (b - a);

  function noiseBuffer(seconds, brown) {                     // white noise, or brown (deep, like surf far off)
    const n = Math.floor(ctx.sampleRate * seconds), b = ctx.createBuffer(1, n, ctx.sampleRate), d = b.getChannelData(0);
    let last = 0;
    for (let i = 0; i < n; i++) {
      const w = Math.random() * 2 - 1;
      if (brown) { last = (last + 0.02 * w) / 1.02; d[i] = last * 3.5; } else d[i] = w;
    }
    const x = Math.floor(ctx.sampleRate * 0.25);              // fold the tail into the head so the loop has no click
    for (let i = 0; i < x; i++) { const k = i / x; d[i] = d[i] * k + d[n - x + i] * (1 - k); }
    return b;
  }
  let white = null;
  function lfo(hz, depth, into) {                            // a slow wave, played by the audio clock
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.value = hz; g.gain.value = depth; o.connect(g); g.connect(into); o.start();
  }

  function build() {
    master = ctx.createGain(); master.gain.value = muted ? 0 : volume; master.connect(ctx.destination);
    bed = ctx.createGain(); bed.gain.value = 1;                        // wind, swell and waves: almost silent while a song plays
    dip = ctx.createGain(); dip.gain.value = 1; bed.connect(dip); dip.connect(master);   // and lower under each short sound (hush)
    // the swell: brown noise, low, rising and falling (two slow waves, never in step)
    const sea = ctx.createBufferSource(); sea.buffer = noiseBuffer(6, true); sea.loop = true; sea.start();
    const seaLP = ctx.createBiquadFilter(); seaLP.type = 'lowpass'; seaLP.frequency.value = 480;
    seaGain = ctx.createGain(); seaGain.gain.value = 0.18;
    sea.connect(seaLP); seaLP.connect(seaGain); seaGain.connect(bed);
    lfo(0.083, 0.06, seaGain.gain); lfo(0.031, 0.04, seaGain.gain);
    white = noiseBuffer(4, false);
    waveBus = ctx.createGain(); waveBus.gain.value = 1; waveBus.connect(bed);
    // the wind: white noise through a band that opens with the wind
    const air = ctx.createBufferSource(); air.buffer = noiseBuffer(5, false); air.loop = true; air.start();
    windBand = ctx.createBiquadFilter(); windBand.type = 'bandpass'; windBand.frequency.value = 500; windBand.Q.value = 0.9;
    windGain = ctx.createGain(); windGain.gain.value = 0;
    air.connect(windBand); windBand.connect(windGain); windGain.connect(bed);
    lfo(0.21, 120, windBand.frequency);                       // a whistle that wanders a little
    // the rain: white noise, high and soft, a hiss on the roofs and the stones; silent until a squall (FX plan stage 4)
    const wet = ctx.createBufferSource(); wet.buffer = noiseBuffer(5, false); wet.loop = true; wet.start();
    const wetHP = ctx.createBiquadFilter(); wetHP.type = 'highpass'; wetHP.frequency.value = 1400;
    const wetLP = ctx.createBiquadFilter(); wetLP.type = 'lowpass'; wetLP.frequency.value = 7000;
    rainGain = ctx.createGain(); rainGain.gain.value = 0;
    wet.connect(wetHP); wetHP.connect(wetLP); wetLP.connect(rainGain); rainGain.connect(bed);
    fxBus = ctx.createGain(); fxBus.gain.value = sfxLevel; fxBus.connect(master);
    // the market's murmur (VISTA_PLAN E): a recording looped under everything, in the bed (so it falls away under a song
    // and steps back under each short sound), louder the nearer the market, by day; only on a page with moving places
    murmurLP = ctx.createBiquadFilter(); murmurLP.type = 'lowpass'; murmurLP.frequency.value = 4500;   // across the square: no word stands out
    murmurGain = ctx.createGain(); murmurGain.gain.value = 0; murmurLP.connect(murmurGain); murmurGain.connect(bed);
    load(murmurName);
    for (const k in KINDS) nextAt[k] = ctx.currentTime + rand(4, KINDS[k].every[1] * 0.6);
    for (const k in KINDS) for (const f of KINDS[k].files) load(f);
    load(BANDO);
  }
  async function load(name) {
    try {
      const r = await fetch('/static/sfx/' + name + '.mp3');
      if (r.ok) bufs[name] = await ctx.decodeAudioData(await r.arrayBuffer());
    } catch (e) { /* a missing sound is left out */ }
  }

  function seamless(b) {                                     // a recording made to loop: its tail folded into its head, so the joint has no click
    const sr = b.sampleRate, x = Math.floor(sr * 1.5), n = b.length - x, out = ctx.createBuffer(1, n, sr), src = b.getChannelData(0), d = out.getChannelData(0);
    for (let i = 0; i < n; i++) d[i] = src[i];
    for (let i = 0; i < x; i++) { const k = i / x; d[i] = src[i] * k + src[n + i] * (1 - k); }
    return out;
  }
  function murmurOn() {                                      // the loop starts once its file is in, from anywhere in it
    if (murmurSrc || !bufs[murmurName]) return;
    const s = ctx.createBufferSource(); s.buffer = seamless(bufs[murmurName]); s.loop = true; s.connect(murmurLP);
    s.start(ctx.currentTime + 0.1, rand(0, s.buffer.duration)); murmurSrc = s;
  }
  // A wave breaking: a burst of noise whose band opens and closes, the rush up the stones and the hiss back.
  let nextWave = 0;
  function wave(at) {
    const s = ctx.createBufferSource(); s.buffer = white;
    const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.Q.value = 0.7;
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 2400;
    const g = ctx.createGain(), pan = ctx.createStereoPanner();
    const big = rand(0.6, 1), up = rand(0.9, 1.6), back = rand(2.5, 4.5);
    bp.frequency.setValueAtTime(260, at); bp.frequency.linearRampToValueAtTime(900 + 500 * big, at + up); bp.frequency.exponentialRampToValueAtTime(320, at + up + back);
    g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(0.11 * big, at + up); g.gain.exponentialRampToValueAtTime(0.0001, at + up + back);
    pan.pan.value = rand(-0.6, 0.6);
    s.connect(bp); bp.connect(lp); lp.connect(g); g.connect(pan); pan.connect(waveBus);
    s.start(at, rand(0, 3)); s.stop(at + up + back + 0.1);
  }

  // Rigging and timbers creaking: a slow stick-slip, a train of short ticks whose rate bends up and down, through a
  // woody band.  Two or three groans, then quiet.
  // The plan is drawn first, so the scheduler knows the creak's true length (QA 2026-12-14: planned as 3 s, it ran to
  // 4.25 s and could reach into a song).
  function creakPlan() {
    const parts = [];
    let t = 0;
    for (let k = 0, n = 2 + Math.floor(rand(0, 2)); k < n; k++) {
      const len = rand(0.35, 0.8);
      parts.push([t, len]);
      t += len + rand(0.25, 0.9);
    }
    const last = parts[parts.length - 1];
    return { parts, len: last[0] + last[1] + 0.05 };
  }
  function creak(at, lvl, out, plan) {
    plan = plan || creakPlan();
    for (const [off, len] of plan.parts) {
      const t = at + off, o = ctx.createOscillator(), bp = ctx.createBiquadFilter(), g = ctx.createGain();
      o.type = 'sawtooth';
      const f0 = rand(55, 95);
      o.frequency.setValueAtTime(f0, t); o.frequency.linearRampToValueAtTime(f0 * rand(1.3, 1.9), t + len * 0.6); o.frequency.linearRampToValueAtTime(f0 * 1.1, t + len);
      bp.type = 'bandpass'; bp.frequency.value = rand(450, 900); bp.Q.value = 5;
      g.gain.setValueAtTime(0, t); g.gain.linearRampToValueAtTime(lvl, t + 0.06); g.gain.setValueAtTime(lvl, t + len - 0.1); g.gain.linearRampToValueAtTime(0, t + len);
      o.connect(bp); bp.connect(g); g.connect(out);
      o.start(t); o.stop(t + len + 0.05);
    }
    return plan.len;
  }
  // A gun fired from a ship's side, a mile off: a low thump, a burst of rumbling noise that dies over seconds, and its
  // echo off the walls.  A salute is three, a few seconds apart.
  function boom(at, lvl, out) {
    // the report: a short, bright crack, the part a laptop's speaker can play (the rumble alone read as surf)
    const c = ctx.createBufferSource(); c.buffer = white;
    const cb = ctx.createBiquadFilter(); cb.type = 'bandpass'; cb.frequency.value = rand(900, 1400); cb.Q.value = 0.6;
    const cg = ctx.createGain(); cg.gain.setValueAtTime(0.0001, at); cg.gain.exponentialRampToValueAtTime(lvl * 1.6, at + 0.005); cg.gain.exponentialRampToValueAtTime(0.0001, at + 0.25);
    c.connect(cb); cb.connect(cg); cg.connect(out); c.start(at, rand(0, 2)); c.stop(at + 0.3);
    const s = ctx.createBufferSource(); s.buffer = white;
    const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.setValueAtTime(2500, at); lp.frequency.exponentialRampToValueAtTime(150, at + 1.5);
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(lvl, at + 0.02); g.gain.exponentialRampToValueAtTime(0.0001, at + 3.2);
    s.connect(lp); lp.connect(g); g.connect(out); s.start(at, rand(0, 2)); s.stop(at + 3.3);
    const o = ctx.createOscillator(), og = ctx.createGain();
    o.frequency.setValueAtTime(70, at); o.frequency.exponentialRampToValueAtTime(32, at + 0.6);
    og.gain.setValueAtTime(0.0001, at); og.gain.exponentialRampToValueAtTime(lvl * 0.6, at + 0.015); og.gain.exponentialRampToValueAtTime(0.0001, at + 0.9);
    o.connect(og); og.connect(out); o.start(at); o.stop(at + 1);
    const d = ctx.createDelay(2); d.delayTime.value = rand(0.7, 1.1);           // the echo off the walls
    const dg = ctx.createGain(); dg.gain.value = 0.3; const dl = ctx.createBiquadFilter(); dl.type = 'lowpass'; dl.frequency.value = 900;
    g.connect(d); cg.connect(d); d.connect(dl); dl.connect(dg); dg.connect(out);
    return 3.4;
  }
  // A mason's or a carpenter's hammer at a works: a few blows, each a sharp click, a ring and a thud, with a short
  // echo off the walls; now and then two quick taps (a chisel).  Drawn first, like the creak, so its length is known.
  function hammerPlan() {
    const hits = []; let t = 0;
    for (let k = 0, n = 3 + Math.floor(rand(0, 4)); k < n; k++) { hits.push([t, rand(0.75, 1)]); if (Math.random() < 0.25) { t += 0.16; hits.push([t, rand(0.4, 0.6)]); } t += rand(0.5, 0.8); }
    return { hits, ring: rand(650, 1100), len: t + 0.4 };
  }
  function hammer(at, lvl, out, plan) {
    plan = plan || hammerPlan();
    const echo = ctx.createDelay(1); echo.delayTime.value = rand(0.09, 0.16); const eg = ctx.createGain(); eg.gain.value = 0.25; echo.connect(eg); eg.connect(out);
    for (const [off, f] of plan.hits) {
      const t = at + off, v = lvl * f;
      const c = ctx.createBufferSource(); c.buffer = white; const cb = ctx.createBiquadFilter(); cb.type = 'bandpass'; cb.frequency.value = rand(2500, 3800); cb.Q.value = 1.2;
      const cg = ctx.createGain(); cg.gain.setValueAtTime(0.0001, t); cg.gain.exponentialRampToValueAtTime(v, t + 0.002); cg.gain.exponentialRampToValueAtTime(0.0001, t + 0.035);
      c.connect(cb); cb.connect(cg); cg.connect(out); cg.connect(echo); c.start(t, rand(0, 3)); c.stop(t + 0.05);
      const o = ctx.createOscillator(), og = ctx.createGain(); o.type = 'triangle'; o.frequency.value = plan.ring * rand(0.97, 1.03);
      og.gain.setValueAtTime(0.0001, t); og.gain.exponentialRampToValueAtTime(v * 0.6, t + 0.003); og.gain.exponentialRampToValueAtTime(0.0001, t + 0.16);   // the ring: in the band a laptop plays (measured 2026-12-21: under the bed before)
      o.connect(og); og.connect(out); og.connect(echo); o.start(t); o.stop(t + 0.1);
      const d = ctx.createOscillator(), dg = ctx.createGain(); d.frequency.setValueAtTime(140, t); d.frequency.exponentialRampToValueAtTime(70, t + 0.06);
      dg.gain.setValueAtTime(0.0001, t); dg.gain.exponentialRampToValueAtTime(v * 0.5, t + 0.004); dg.gain.exponentialRampToValueAtTime(0.0001, t + 0.08);
      d.connect(dg); dg.connect(out); d.start(t); d.stop(t + 0.1);
    }
    return plan.len;
  }
  // The ox-cart going by: the solid wheels' rumble on the stones, a knock each time a wheel's flat comes round, and the
  // ungreased axle's squeal that the colonial carreta was known for.
  function cartPlan() {
    const len = rand(4, 6), knocks = [], squeals = [];
    for (let t = rand(0.2, 0.5); t < len - 0.3; t += rand(0.45, 0.75)) knocks.push(t);
    for (let k = 0, n = 1 + Math.floor(rand(0, 3)); k < n; k++) squeals.push([rand(0.3, len - 1.2), rand(0.5, 0.9)]);
    return { len, knocks, squeals };
  }
  function cartRoll(at, lvl, out, plan) {
    plan = plan || cartPlan();
    const s = ctx.createBufferSource(); s.buffer = noiseBuffer(3, true); s.loop = true;
    const lp = ctx.createBiquadFilter(); lp.type = 'bandpass'; lp.frequency.value = 420; lp.Q.value = 0.8;   // the rumble where a laptop can play it (a 260 Hz low-pass was lost under the bed: measured 2026-12-21)
    const g = ctx.createGain(); g.gain.setValueAtTime(0.0001, at); g.gain.exponentialRampToValueAtTime(lvl * 0.9, at + 1.2); g.gain.setValueAtTime(lvl * 0.9, at + plan.len - 1.4); g.gain.exponentialRampToValueAtTime(0.0001, at + plan.len);
    s.connect(lp); lp.connect(g); g.connect(out); s.start(at, rand(0, 2)); s.stop(at + plan.len + 0.1);
    for (const t0 of plan.knocks) {
      const t = at + t0, env = Math.max(0.05, Math.min(1, t0 / 1.2, (plan.len - t0) / 1.4)), k = ctx.createBufferSource(); k.buffer = white;   // a wooden thunk: noise through a woody band, short
      const kb = ctx.createBiquadFilter(); kb.type = 'bandpass'; kb.frequency.value = rand(480, 700); kb.Q.value = 2.5;
      const kg = ctx.createGain(); kg.gain.setValueAtTime(0.0001, t); kg.gain.exponentialRampToValueAtTime(lvl * 1.2 * env, t + 0.004); kg.gain.exponentialRampToValueAtTime(0.0001, t + 0.09);
      k.connect(kb); kb.connect(kg); kg.connect(out); k.start(t, rand(0, 3)); k.stop(t + 0.1);
    }
    for (const [off, len] of plan.squeals) {
      const t = at + off, o = ctx.createOscillator(), bp = ctx.createBiquadFilter(), sg = ctx.createGain(); o.type = 'sawtooth';
      const f0 = rand(170, 240); o.frequency.setValueAtTime(f0, t); o.frequency.linearRampToValueAtTime(f0 * rand(1.4, 1.8), t + len * 0.5); o.frequency.linearRampToValueAtTime(f0 * 1.15, t + len);
      bp.type = 'bandpass'; bp.frequency.value = rand(1100, 1600); bp.Q.value = 7;
      sg.gain.setValueAtTime(0, t); sg.gain.linearRampToValueAtTime(lvl * 0.8, t + 0.08); sg.gain.setValueAtTime(lvl * 0.8, t + len - 0.12); sg.gain.linearRampToValueAtTime(0, t + len);
      o.connect(bp); bp.connect(sg); sg.connect(out); o.start(t); o.stop(t + len + 0.05);
    }
    return plan.len;
  }
  // The crier's drummer: a roll on a side drum that swells and falls, then three strokes, before the crier reads.
  // Each stroke is the snares' rattle (noise, high) and the shell's knock (a falling tone).
  const DRUM_LEN = 2.2 + 3 * 0.38 + 0.3;
  function stroke(t, v, out) {
    const n = ctx.createBufferSource(); n.buffer = white; const nb = ctx.createBiquadFilter(); nb.type = 'bandpass'; nb.frequency.value = rand(2000, 2600); nb.Q.value = 0.8;
    const ng = ctx.createGain(); ng.gain.setValueAtTime(0.0001, t); ng.gain.exponentialRampToValueAtTime(v, t + 0.003); ng.gain.exponentialRampToValueAtTime(0.0001, t + 0.13);
    n.connect(nb); nb.connect(ng); ng.connect(out); n.start(t, rand(0, 3)); n.stop(t + 0.15);
    const o = ctx.createOscillator(), og = ctx.createGain(); o.type = 'triangle'; o.frequency.setValueAtTime(420, t); o.frequency.exponentialRampToValueAtTime(260, t + 0.1);   // the shell's knock high enough for a laptop
    og.gain.setValueAtTime(0.0001, t); og.gain.exponentialRampToValueAtTime(v * 0.7, t + 0.004); og.gain.exponentialRampToValueAtTime(0.0001, t + 0.16);
    o.connect(og); og.connect(out); o.start(t); o.stop(t + 0.17);
  }
  function drum(at, lvl, out) {
    for (let t = 0; t < 2.2; t += 1 / 15) { const sw = Math.sin(Math.PI * Math.min(1, t / 2.2)) * 0.7 + 0.3; stroke(at + t + rand(-0.006, 0.006), lvl * 0.45 * sw, out); }
    for (let k = 0; k < 3; k++) stroke(at + 2.2 + 0.1 + k * 0.38, lvl * (k === 2 ? 1 : 0.8), out);
    return DRUM_LEN;
  }
  // Then the crier's own voice: "¡Oíd, oíd! Por mandado del señor gobernador se hace saber a todos los vecinos de esta
  // ciudad." Made with SJinn (VISTA_PLAN E, 2026-12-22), the words checked by transcription; from his side, as loud as he is near.
  const BANDO = 'bando', BANDO_GAIN = 1.0;
  function bandoAt(at, lvl, pn) {
    const b = bufs[BANDO]; if (!b) return 0;
    const s = ctx.createBufferSource(), g = ctx.createGain(), pan = ctx.createStereoPanner(); s.buffer = b;
    g.gain.value = BANDO_GAIN * lvl; pan.pan.value = clampPan(0.85 * pn);
    s.connect(g); g.connect(pan); pan.connect(fxBus); s.start(at);
    told('bando', at, b.duration, 'crier');
    return b.duration;
  }
  function drumNow(at, trial) {                                 // the roll, from the crier's side of the picture, as loud as he is near; then his voice
    const [nr, pn] = placeOf(mood, 'crier'), pan = ctx.createStereoPanner(), lvl = trial ? 1 : 0.45 + 0.55 * nr; pan.pan.value = clampPan(0.85 * pn); pan.connect(fxBus);
    drum(at, 1.0 * lvl, pan);   // levels measured in a laptop's band (a 300 Hz high-pass), 2026-12-21: the roll's top about 15 dB over the bed, under clipping
    told('drum', at, DRUM_LEN, 'crier');
    const len = DRUM_LEN + bandoAt(at + DRUM_LEN + 0.4, lvl, pn) + 0.4;
    hush(at, len);
    if (trial) return;
    quietUntil = at + len + GAP; lastCrier = at;
  }
  // The sea and the wind step back under each short sound, so it is heard: a live recording (2026-12-15, laptop band)
  // found the gulls and the creaks no louder than the waves under them, and Daniel heard none.  On its own gain, so
  // the songs' ducking (duck) is untouched.
  const DIP = 0.3;                                           // about 10 dB
  const MURMUR = 0.9;                                        // the murmur's level at the market's middle: about 12 dB over the bed there, steady (measured 2026-12-22)
  function hush(at, len) { dip.gain.setTargetAtTime(DIP, Math.max(ctx.currentTime, at - 0.4), 0.12); dip.gain.setTargetAtTime(1, at + len, 0.8); }
  // How near the camera is to a sound's place, 0..1; null when the sound has no place (rooster, donkey) or the page
  // gives none (fx=0): then the sound is exactly as before places (QA 2026-12-14): its own interval and level, any side.
  let placed = false;
  function nearness(K) { return K.near && placed ? (PLACES.includes(K.near) ? placeOf(mood, K.near)[0] : mood[K.near] || 0) : null; }
  // Left or right: a sound with a place comes from the side its place is on in the picture (the page's harbourPan /
  // marketPan, -1 left .. 1 right), spread a little; one without from anywhere.  Then the page is told, for its sound
  // map (?sounds=1).
  const clampPan = x => Math.max(-0.9, Math.min(0.9, x));
  function panOf(K, spread) { return nearness(K) !== null ? clampPan(0.85 * (PLACES.includes(K.near) ? placeOf(mood, K.near)[1] : mood[K.near + 'Pan'] || 0) + rand(-0.15, 0.15)) : rand(-spread, spread); }
  function told(kind, at, len, place) { const f = window.Ambience && Ambience.onSound; if (f) try { f(kind, at - ctx.currentTime, len, place || null); } catch (e) { /* the page's map only */ } }
  function pick(kind) {                                       // which file, and how long a piece of it
    const K = KINDS[kind];
    if (K.synth) { const plan = K.plan(); return { synth: K.synth, len: plan.len, plan }; }
    const have = K.files.filter(f => bufs[f]);
    if (!have.length) return null;
    const b = bufs[have[Math.floor(Math.random() * have.length)]];
    let off = 0, len = b.duration;
    if (K.piece) { len = Math.min(b.duration, rand(K.piece[0], K.piece[1])); off = K.head ? 0 : rand(0, b.duration - len); }
    return { b, off, len };
  }
  function shot(kind, at, p) {
    const K = KINDS[kind], nr = nearness(K);
    if (p.synth) {                                            // made in code: its own level, near or far by the camera
      const pan = ctx.createStereoPanner(); pan.pan.value = panOf(K, 0.6); pan.connect(fxBus);
      const len = p.synth(at, K.gain * (nr === null ? 1 : 0.4 + 0.6 * nr), pan, p.plan);
      hush(at, len); told(kind, at, len, K.near);
      return len;
    }
    const b = p.b, off = p.off, len = p.len;
    const s = ctx.createBufferSource(); s.buffer = b;
    const g = ctx.createGain(), pan = ctx.createStereoPanner(), far = ctx.createBiquadFilter();
    const dist = rand(0, 1) * (nr === null ? 1 : 1 - 0.7 * nr);   // near or across the square: quieter and duller far off; close by at its place
    far.type = 'lowpass'; far.frequency.value = 9000 - 6000 * dist;
    pan.pan.value = panOf(K, 0.8);
    const lvl = K.gain * (1 - 0.55 * dist) * (nr === null ? 1 : 0.7 + 0.5 * nr);   // a little louder near its place
    const f = Math.min(K.head ? 2.5 : 0.4, len / 4), f0 = K.head ? 0.01 : f;   // a sound played from its start keeps its attack, and dies away slowly
    g.gain.setValueAtTime(0, at); g.gain.linearRampToValueAtTime(lvl, at + f0);
    g.gain.setValueAtTime(lvl, at + len - f); g.gain.linearRampToValueAtTime(0, at + len);
    s.connect(far); far.connect(g); g.connect(pan); pan.connect(fxBus);
    s.start(at, off, len);
    hush(at, len); told(kind, at, len, K.near);
    return len;
  }

  // The songs' times, on this clock, straight from static/music.js: the page's own word (setMood music) comes from its
  // drawing loop, which stops while the tab is hidden.  The bed is ducked on the audio clock for each song as it is
  // scheduled, so it falls and comes back on time even when the page is not drawing.
  let songKey = null;
  function songNow(now) {
    const w = window.Music && Music.window ? Music.window() : null;
    if (!w) return mood.music ? { start: now - 1, end: Infinity } : null;
    return { start: now + w.start, end: now + w.end };
  }
  function duck(song, now) {
    if (!song || !isFinite(song.end)) return;
    const key = Math.round(song.start * 10);
    if (key === songKey) return;
    songKey = key;
    bed.gain.cancelScheduledValues(now);
    bed.gain.setTargetAtTime(0.15, Math.max(now, song.start - 0.5), 1.2);   // the song alone
    bed.gain.setTargetAtTime(1, song.end - 1, 2.5);                         // then the wind and the sea come back
  }

  function guns(at, trial) {                                  // a salute: three guns 2.6 s apart; then quiet
    const at_ = mood.salutePan !== null, sp = at_ ? mood.salutePan : mood.harbourPan || 0, sn = at_ && mood.salute !== null ? mood.salute : mood.harbour;
    const pan = ctx.createStereoPanner(); pan.pan.value = clampPan(0.85 * sp); pan.connect(fxBus);   // from the bay, or from the ship herself where the page says where she is
    const lvl = 0.9 * (0.5 + 0.5 * sn);
    hush(at, SALUTE_LEN); told('salute', at, SALUTE_LEN, 'harbour');
    for (let k = 0; k < 3; k++) boom(at + k * 2.6, lvl, pan);
    if (trial) return;                                        // Ambience.hear: heard now, the real salutes' timing untouched
    quietUntil = at + SALUTE_LEN + GAP; lastSalute = at;
  }

  function pump() {
    if (!ctx || ctx.state !== 'running') return;
    // a hidden tab's timers may run only once a minute: then look a minute ahead (one-hour soak, 2026-12-07)
    const now = ctx.currentTime, ahead = now + (document.hidden ? 65 : 2);
    const song = songNow(now);
    duck(song, now);
    if (saluteAsk >= 0) {                                     // a salute asked for: first claim on the next clear quiet
      let at = Math.max(now + 0.3, quietUntil);
      if (song && !(at + SALUTE_LEN + 1 < song.start)) at = Math.max(at, song.end + 1.01);   // a song on or close: just after it (QA: else a gull slipped in first)
      if (now - saluteAsk > SALUTE_WAIT) saluteAsk = -1;
      else if (at <= ahead) { guns(at); saluteAsk = -1; }
    }
    if (crierAsk >= 0 && saluteAsk < 0) {                     // the crier's drum: the next clear quiet, if it comes soon; never over a song or ahead of a salute
      let at = Math.max(now + 0.3, quietUntil);
      if (song && !(at + DRUM_LEN + 1 + (bufs[BANDO] ? bufs[BANDO].duration + 0.8 : 0) < song.start)) at = Math.max(at, song.end + 1.01);
      if (now - crierAsk > CRIER_WAIT) crierAsk = -1;
      else if (at <= ahead && at - crierAsk <= CRIER_WAIT) { drumNow(at); crierAsk = -1; }
    }
    murmurOn();
    if (nextWave < now) nextWave = now + 0.5;                 // a tab whose timers were held back starts from now
    while (nextWave < ahead) { wave(nextWave); nextWave += rand(5, 10); }
    for (const k in KINDS) {
      if (nextAt[k] > ahead || saluteAsk >= 0 || crierAsk >= 0) continue;        // a salute asked for has the next quiet: no short sound starts ahead of it (studio QA, 2026-12-17)
      const at = Math.max(nextAt[k], now + 0.1, quietUntil);
      if (at > ahead) continue;                                 // another sound still has the floor: wait for it
      const p = KINDS[k].when(mood) ? pick(k) : null;
      // a song plays alone: nothing that would still sound when it starts, or start before it ends
      const clear = p && (!song || at + p.len + 1 < song.start || at > song.end + 1);
      if (clear) { shot(k, at, p); quietUntil = at + p.len + GAP; }
      const nr = nearness(KINDS[k]);
      nextAt[k] = at + rand(KINDS[k].every[0], KINDS[k].every[1]) / (nr === null ? 1 : 0.5 + 1.5 * nr);   // twice as often near its place, half far off
    }
  }

  function begin() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    build();
    timer = setInterval(pump, 250);
    const wake = () => { if (ctx.state !== 'running') ctx.resume(); };
    for (const ev of ['pointerdown', 'pointerup', 'mousedown', 'click', 'touchend', 'keydown']) window.addEventListener(ev, wake, true);   // any of the browser's own signs of a person at the page; caught before the page's own handlers (the 3D view's camera took the press and the sound never woke)
  }

  window.Ambience = {
    start(vol) { if (typeof vol === 'number' && vol >= 0) volume = Math.min(1, vol); begin(); if (master) master.gain.value = muted ? 0 : volume; },
    mix(m) {
      if (m && typeof m.sfx === 'number' && isFinite(m.sfx)) { sfxLevel = Math.max(0, Math.min(2, m.sfx)); if (fxBus) fxBus.gain.setTargetAtTime(sfxLevel, ctx.currentTime, 0.05); }
      if (m && typeof m.murmur === 'string' && /^[a-z0-9_]+$/.test(m.murmur) && m.murmur !== murmurName) {   // another recording for the murmur: the old loop stops, the new one starts once loaded
        murmurName = m.murmur; if (murmurSrc) { try { murmurSrc.stop(); } catch (e) { /* not started */ } murmurSrc = null; }
        if (ctx && !bufs[murmurName]) load(murmurName);
      }
      return { sfx: sfxLevel, murmur: murmurName };
    },
    toggle() { begin(); muted = !muted; if (master) master.gain.setTargetAtTime(muted ? 0 : volume, ctx.currentTime, 0.05); return !muted; },
    setMood(m) {
      if (!ctx) return;
      if ('wind' in m) {
        const w = Math.max(0, Math.min(1, +m.wind || 0));
        if (Math.abs(w - lastWind) > 0.02) {                  // the page calls every frame: move the sound only when the wind has
          lastWind = w;
          windGain.gain.setTargetAtTime(0.012 + 0.07 * w * w, ctx.currentTime, 0.6);
          windBand.frequency.setTargetAtTime(380 + 700 * w, ctx.currentTime, 0.8);
        }
      }
      if ('rain' in m) {
        const r = Math.max(0, Math.min(1, +m.rain || 0));
        if (Math.abs(r - lastRain) > 0.02 || (r === 0 && lastRain > 0)) { lastRain = r; rainGain.gain.setTargetAtTime(0.11 * r, ctx.currentTime, 0.8); }
      }
      if (m.places && typeof m.places === 'object') for (const k of PLACES) { const v = m.places[k]; mood.places[k] = v ? [Math.max(0, Math.min(1, +v[0] || 0)), Math.max(-1, Math.min(1, +v[1] || 0)), !!v[2]] : [0, 0, false]; }
      if (murmurGain) {                                       // the murmur: by day, on a page that gives the moving places, as near as the market is; the rain thins it
        const any = Object.keys(mood.places).length > 0, mk = 'market' in m ? Math.max(0, Math.min(1, +m.market || 0)) : mood.market;
        const v = any && !mood.night && !(('night' in m) && m.night) ? MURMUR * Math.pow(mk, 1.3) * (1 - 0.5 * lastRain) : 0;
        if (Math.abs(v - lastMurmur) > 0.004) { lastMurmur = v; murmurGain.gain.setTargetAtTime(v, ctx.currentTime, 1.5); }
      }
      for (const k of ['harbourPan', 'marketPan']) if (k in m) mood[k] = Math.max(-1, Math.min(1, +m[k] || 0));
      if ('salutePan' in m) mood.salutePan = m.salutePan === null || m.salutePan === undefined ? null : Math.max(-1, Math.min(1, +m.salutePan || 0));
      if ('salute' in m) mood.salute = m.salute === null || m.salute === undefined ? null : Math.max(0, Math.min(1, +m.salute || 0));
      const first = !placed && ('harbour' in m || 'market' in m);
      if (first) placed = true;                                // from now on the one-shots follow the places
      for (const k of ['harbour', 'market']) if (k in m) {
        const v = Math.max(0, Math.min(1, +m[k] || 0));
        if (first || Math.abs(v - mood[k]) > 0.03) {         // the first word always sets the sea (QA: inland, it kept the build level)
          mood[k] = v;
          if (k === 'harbour') {                              // the swell and the waves on the stones: louder over the water
            seaGain.gain.setTargetAtTime(0.18 * (0.7 + 0.75 * v), ctx.currentTime, 1.5);   // never below the swell's own swing
            waveBus.gain.setTargetAtTime(0.6 + 0.8 * v, ctx.currentTime, 1.5);
          }
        }
      }
      if ('night' in m) mood.night = !!m.night;
      if ('dawn' in m) mood.dawn = !!m.dawn;
      if ('music' in m && !!m.music !== mood.music) {
        mood.music = !!m.music;                                 // used only without static/music.js's song times
        if (!(window.Music && Music.window && Music.window()))
          bed.gain.setTargetAtTime(mood.music ? 0.15 : 1, ctx.currentTime, mood.music ? 1.2 : 2.5);
      }
    },
    salute(go) {                                               // three guns, in the next clear quiet (pump), never over a song; salute(false): an ask not yet fired is withdrawn (her ship is going out)
      if (go === false) { const was = saluteAsk >= 0; saluteAsk = -1; return was; }
      if (!ctx || ctx.state !== 'running' || !white) return false;
      const now = ctx.currentTime;
      if (saluteAsk >= 0 || now - lastSalute < SALUTE_EVERY) return false;
      saluteAsk = now;
      return true;
    },
    crier() {                                                  // the crier is about to read: his drum in the next clear quiet (pump), if he is near enough to hear
      if (!ctx || ctx.state !== 'running' || !white) return false;
      const now = ctx.currentTime;
      if (crierAsk >= 0 || saluteAsk >= 0 || now - lastCrier < CRIER_EVERY || placeOf(mood, 'crier')[0] < 0.2 || mood.night) return false;
      crierAsk = now; return true;
    },
    hear(kind) {                                               // to judge a sound now: Ambience.hear('salute' | 'creak' | 'hammer' | 'cart' | 'drum'), or a file by name ('bell')
      if (!ctx) return false;
      const at = ctx.currentTime + 0.2;
      if (kind === 'salute') guns(at, true);
      else if (kind === 'drum') drumNow(at, true);
      else if (kind === 'bando') { const len = bandoAt(at, 1, placeOf(mood, 'crier')[1]); if (!len) return false; hush(at, len); }
      else if (kind === 'hammer' || kind === 'cart') { const K = KINDS[kind], pan = ctx.createStereoPanner(); pan.pan.value = panOf(K, 0.6); pan.connect(fxBus); const len = K.synth(at, K.gain, pan); hush(at, len); told(kind, at, len, K.near); }
      else if (bufs[kind]) {                                   // a recording by its file name (Ambience.hear('bell')), whole, as its kind would play it
        const k = Object.keys(KINDS).find(n => KINDS[n].files.includes(kind)), b = bufs[kind];
        shot(k, at, { b, off: 0, len: KINDS[k].piece && KINDS[k].head ? Math.min(b.duration, KINDS[k].piece[1]) : b.duration });
      }
      else if (kind === 'creak') { const pan = ctx.createStereoPanner(); pan.pan.value = panOf(KINDS.creak, 0.6); pan.connect(fxBus); const len = creak(at, KINDS.creak.gain, pan); hush(at, len); told('creak', at, len, 'harbour'); }
      else return false;
      return true;
    },
    loaded() { return Object.keys(bufs).length; },
    look() { return ctx && { t: +ctx.currentTime.toFixed(2), mood: Object.assign({}, mood), crier: { waiting: crierAsk >= 0, last: +(lastCrier - ctx.currentTime).toFixed(1) }, next: Object.fromEntries(Object.keys(nextAt).map(k => [k, +(nextAt[k] - ctx.currentTime).toFixed(1)])), quiet: +(quietUntil - ctx.currentTime).toFixed(1), salute: { waiting: saluteAsk >= 0, last: +(lastSalute - ctx.currentTime).toFixed(1) }, murmur: { name: murmurName, loaded: !!bufs[murmurName], on: !!murmurSrc, gain: +murmurGain.gain.value.toFixed(3) } }; },   // for the page's checks
    state() { return !ctx ? 'off' : muted ? 'muted' : ctx.state === 'running' ? 'on' : 'waiting'; },
  };
})();
