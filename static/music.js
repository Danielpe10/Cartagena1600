/* Cartagena 1600 — the town's music, written in code.

   A cumbia groove (güiro, llamador, tambora, bass on one and three) under a Spanish guitar line in A minor.
   Nothing is downloaded and nothing is licensed: every sound is made here with the Web Audio API.

   The page calls:
     Music.start()                     begin (browsers allow sound only after a click or key; OBS needs none)
     Music.toggle()                    mute / unmute
     Music.setMood({night, busy})      night: true/false; busy: 0..1 (how lively the market is)
     Music.fill()                      a drum fill, for news
     Music.state()                     'off' | 'waiting' | 'on' | 'muted'
     Music.source()                    'track' (static/music/town.mp3 is playing) | 'code' (the band below)
     Music.render(seconds)             offline render -> Float32Array pair, for checking the mix (QA)
     Music.setRest(seconds)            about how long the sea plays alone between two songs (0: one song after another)
     Music.resting()                   true while no song plays
     Music.cue(inS, minRest)           a cue (the fleet home, after its salute): the next song brought forward to inS
                                       seconds from now, if no song plays and the sea has had minRest s of its rest

   Why it rests: the approved clips used to be woven into one loop of about 2.4 minutes that came round some
   25 times an hour, and Daniel asked that the music he likes not be worn out (2026-12-06, 2026-12-07).
   Now each song plays twice through on its own, then the sea for about restS seconds, then the next song.
*/
(function () {
  'use strict';
  const BPM = 92, STEPS = 16;                               // sixteenth notes in a bar
  const midi = n => 440 * Math.pow(2, (n - 69) / 12);

  // chords as [root (bass), third, fifth] in the guitar's middle register
  const CH = { Am: [45, 60, 64, 69], G: [43, 59, 62, 67], F: [41, 57, 60, 65], E: [40, 56, 59, 64],
               Dm: [38, 57, 62, 65], C: [36, 55, 60, 64] };
  // a bar of melody = [step, note, length in steps]
  const A = [
    ['Am', [[0, 69, 3], [4, 72, 2], [6, 71, 2], [8, 69, 4], [12, 64, 4]]],
    ['Am', [[0, 69, 2], [2, 71, 2], [4, 72, 4], [10, 76, 2], [12, 72, 4]]],
    ['G',  [[0, 74, 3], [4, 71, 2], [6, 67, 2], [8, 71, 4], [12, 74, 4]]],
    ['G',  [[0, 71, 2], [2, 72, 2], [4, 74, 6], [12, 71, 4]]],
    ['F',  [[0, 72, 3], [4, 69, 2], [6, 65, 2], [8, 69, 4], [12, 72, 4]]],
    ['F',  [[0, 69, 2], [2, 71, 2], [4, 72, 6], [12, 69, 4]]],
    ['E',  [[0, 68, 3], [4, 71, 2], [6, 76, 2], [8, 74, 2], [10, 72, 2], [12, 71, 4]]],
    ['E',  [[0, 68, 4], [4, 64, 4], [8, 68, 2], [10, 71, 2], [12, 76, 4]]],
  ];
  const B = [
    ['Am', [[0, 76, 4], [4, 72, 2], [6, 69, 2], [8, 72, 4], [12, 76, 4]]],
    ['Dm', [[0, 77, 4], [4, 74, 2], [6, 69, 2], [8, 74, 6]]],
    ['G',  [[0, 74, 4], [4, 71, 2], [6, 67, 2], [8, 71, 4], [12, 74, 4]]],
    ['C',  [[0, 76, 4], [4, 72, 2], [6, 67, 2], [8, 72, 6]]],
    ['F',  [[0, 72, 2], [2, 74, 2], [4, 77, 4], [8, 76, 2], [10, 74, 2], [12, 72, 4]]],
    ['Dm', [[0, 74, 2], [2, 72, 2], [4, 69, 4], [8, 65, 4], [12, 69, 4]]],
    ['E',  [[0, 68, 2], [2, 71, 2], [4, 74, 2], [6, 77, 2], [8, 76, 4], [12, 71, 4]]],
    ['E',  [[0, 76, 2], [2, 74, 2], [4, 72, 2], [6, 71, 2], [8, 68, 8]]],
  ];
  // the tune: groove alone, then A A B A, round again
  const FORM = [].concat(A.map(b => [b[0], []]), A, A, B, A);

  function Band(ctx, out) {
    const noise = ctx.createBuffer(1, ctx.sampleRate, ctx.sampleRate);
    const nd = noise.getChannelData(0);
    for (let i = 0; i < nd.length; i++) nd[i] = Math.random() * 2 - 1;

    const bus = ctx.createGain(); bus.gain.value = 0.9;
    const comp = ctx.createDynamicsCompressor();
    comp.threshold.value = -16; comp.ratio.value = 3; comp.attack.value = 0.005; comp.release.value = 0.2;
    bus.connect(comp); comp.connect(out);
    // a little room: one feedback delay, quiet
    const dly = ctx.createDelay(1); dly.delayTime.value = 60 / BPM * 0.75;
    const fb = ctx.createGain(); fb.gain.value = 0.22;
    const wet = ctx.createGain(); wet.gain.value = 0.16;
    const send = ctx.createGain(); send.gain.value = 1;
    send.connect(dly); dly.connect(fb); fb.connect(dly); dly.connect(wet); wet.connect(bus);

    function pluck(t, note, len, vol, bright) {               // nylon string: bright attack, quick mellowing
      const f = midi(note);
      const o1 = ctx.createOscillator(), o2 = ctx.createOscillator();
      o1.type = 'triangle'; o2.type = 'sawtooth';
      o1.frequency.value = f; o2.frequency.value = f * 1.003;
      const mix2 = ctx.createGain(); mix2.gain.value = 0.35;
      const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.Q.value = 0.7;
      lp.frequency.setValueAtTime(Math.min(9000, f * (bright || 6)), t);
      lp.frequency.exponentialRampToValueAtTime(Math.max(300, f * 1.5), t + 0.25);
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t);
      g.gain.exponentialRampToValueAtTime(vol, t + 0.006);
      g.gain.exponentialRampToValueAtTime(vol * 0.35, t + 0.12);
      g.gain.exponentialRampToValueAtTime(0.0001, t + Math.max(0.25, len));
      o1.connect(lp); o2.connect(mix2); mix2.connect(lp); lp.connect(g); g.connect(bus); g.connect(send);
      o1.start(t); o2.start(t); o1.stop(t + len + 0.1); o2.stop(t + len + 0.1);
    }
    function bass(t, note, len, vol) {
      const o = ctx.createOscillator(); o.type = 'triangle'; o.frequency.value = midi(note);
      const lp = ctx.createBiquadFilter(); lp.type = 'lowpass'; lp.frequency.value = 500;
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t); g.gain.exponentialRampToValueAtTime(vol, t + 0.012);
      g.gain.exponentialRampToValueAtTime(vol * 0.5, t + len * 0.6);
      g.gain.exponentialRampToValueAtTime(0.0001, t + len);
      o.connect(lp); lp.connect(g); g.connect(bus); o.start(t); o.stop(t + len + 0.05);
    }
    function drum(t, f0, f1, len, vol) {                       // a skin: a sine that falls in pitch
      const o = ctx.createOscillator(); o.type = 'sine';
      o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + len * 0.7);
      const g = ctx.createGain();
      g.gain.setValueAtTime(vol, t); g.gain.exponentialRampToValueAtTime(0.0001, t + len);
      o.connect(g); g.connect(bus); o.start(t); o.stop(t + len + 0.02);
    }
    function shake(t, len, vol, hz) {                          // güiro / maracas: filtered noise
      const s = ctx.createBufferSource(); s.buffer = noise;
      const bp = ctx.createBiquadFilter(); bp.type = 'bandpass'; bp.frequency.value = hz || 6500; bp.Q.value = 1.2;
      const g = ctx.createGain();
      g.gain.setValueAtTime(0.0001, t); g.gain.linearRampToValueAtTime(vol, t + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, t + len);
      s.connect(bp); bp.connect(g); g.connect(bus); s.start(t, Math.random() * 0.5, len + 0.02);
    }
    return { pluck, bass, drum, shake };
  }

  function Player(ctx, out) {
    const band = Band(ctx, out);
    const mood = { night: false, busy: 0.5, fillsOnly: false };   // fillsOnly: a recorded track is playing; keep only the drum fills
    let bar = 0, step = 0, next = 0, fillAt = -1;
    const spb = () => 60 / (BPM * (mood.night ? 0.86 : 1)) / 4;   // seconds per step; the town slows at night

    function playStep(t) {
      const [chord, tune] = FORM[bar % FORM.length], ch = CH[chord], d = spb();
      const quiet = mood.night ? 0.55 : 1, lively = 0.6 + 0.6 * mood.busy;
      const sw = (step % 2 ? d * 0.12 : 0);                       // a little swing on the off sixteenths
      t += sw;
      if (mood.fillsOnly) {
        if (fillAt === bar && step >= 8) band.drum(t, 300 - (step - 8) * 22, 150 - (step - 8) * 8, 0.11, 0.3);
        return;
      }
      // güiro: long, short-short on every beat
      const q = step % 4;
      if (q === 0) band.shake(t, d * 1.6, 0.20 * quiet, 5200);
      else if (q >= 2) band.shake(t, d * 0.5, 0.13 * quiet * lively, 7000);
      // llamador on the off beats, tambora on one, alegre talking in between
      if (step === 4 || step === 12) band.drum(t, 330, 250, 0.12, 0.22 * quiet);
      if (step === 0) band.drum(t, 120, 55, 0.28, 0.28 * quiet);
      if (step === 10 && !mood.night) band.drum(t, 110, 60, 0.2, 0.17);
      if (!mood.night && mood.busy > 0.35 && [3, 6, 11, 14].includes(step)) band.drum(t, 230, 170, 0.1, 0.12 * lively);
      // bass: root, fifth, root an octave up
      if (step === 0) band.bass(t, ch[0], d * 6, 0.24);
      if (step === 8) band.bass(t, ch[0] + 7, d * 3.5, 0.20);
      if (step === 12) band.bass(t, ch[0] + 12, d * 3, 0.18);
      // rhythm guitar: the up-stroke on every off beat
      if (step % 4 === 2) for (let i = 1; i < ch.length; i++) band.pluck(t + i * 0.012, ch[i], d * 1.6, 0.12 * quiet, 6);
      // the tune (an octave lower and softer at night)
      for (const [s, note, len] of tune)
        if (s === step) band.pluck(t, note - (mood.night ? 12 : 0), len * d * 1.15, 0.46 * (mood.night ? 0.7 : 1), 9);
      // a fill when there is news: a run down the drums over the last half bar
      if (fillAt === bar && step >= 8) band.drum(t, 300 - (step - 8) * 22, 150 - (step - 8) * 8, 0.11, 0.26);
    }
    return {
      mood,
      fill() { fillAt = bar; },
      pump(until) {                                               // schedule every step that starts before `until`
        if (next < ctx.currentTime) { next = ctx.currentTime + 0.05; step = 0; }   // fell behind (tab asleep): start a clean bar, never catch up
        while (next < until) {
          playStep(next);
          next += spb();
          if (++step === STEPS) { step = 0; bar++; }
        }
      },
    };
  }

  let ctx = null, master = null, player = null, timer = null, muted = false, volume = 0.7;
  // Recorded songs, if there are any: static/music/town.mp3, town2.mp3 ... town6.mp3, played instead of the code band.
  // One song at a time, twice through, then only the sea (static/ambience.js) for a while, then the next song.
  // Daniel, 2026-12-07: "use [the waves] to space out the different songs so we don't use so much".
  // Every start is scheduled on the audio clock a few seconds ahead; a timer only looks to see if one is due.
  // (A timer that started the music itself once stacked many copies after a tab sat in the background.)
  const TRACK_URLS = ['town', 'town2', 'town3', 'town4', 'town5', 'town6'].map(n => '/static/music/' + n + '.mp3'), XFADE = 2.0, FADE = 2.5;
  let songs = [], trackLP = null, trackBus = null, track = null;
  let restS = 75, nextSongAt = 0, songStart = 0, songEnd = 0, songIdx = 0;
  // How far ahead to schedule.  A hidden tab's timers may run only once a minute (Chrome's throttling), so then the
  // next song is put on the audio clock a minute ahead; it starts on time either way (one-hour soak, 2026-12-07).
  const ahead = () => (document.hidden ? 65 : 3);
  function twice(b) {                                         // the song played twice through, the join cross-faded
    const sr = ctx.sampleRate, x = Math.floor(XFADE * sr), n = b.length, out = ctx.createBuffer(2, 2 * n - x, sr);
    for (let ch = 0; ch < 2; ch++) {
      const src = b.getChannelData(Math.min(ch, b.numberOfChannels - 1)), dst = out.getChannelData(ch);
      for (let i = 0; i < n; i++) {
        dst[i] += src[i] * (i >= n - x ? (n - i) / x : 1);
        dst[n - x + i] += src[i] * (i < x ? i / x : 1);
      }
    }
    return out;
  }
  function songPump() {
    if (!songs.length) return;
    const now = ctx.currentTime;
    if (now + ahead() < nextSongAt) return;
    const at = Math.max(nextSongAt, now + 0.1), buf = songs[songIdx++ % songs.length];
    const src = ctx.createBufferSource(), env = ctx.createGain();
    src.buffer = buf; src.connect(env); env.connect(trackLP);
    env.gain.setValueAtTime(0, at); env.gain.linearRampToValueAtTime(1, at + FADE);
    env.gain.setValueAtTime(1, at + buf.duration - FADE); env.gain.linearRampToValueAtTime(0, at + buf.duration);
    src.start(at); src.stop(at + buf.duration + 0.05);
    track = src; songStart = at; songEnd = at + buf.duration;
    nextSongAt = songEnd + restS * (0.8 + Math.random() * 0.4);   // the sea's turn: never quite the same length
  }
  async function loadTrack() {
    try {
      const bufs = [];
      for (const url of TRACK_URLS) {                             // town.mp3, town2.mp3 ... whichever exist
        const r = await fetch(url, { cache: 'no-store' });
        if (!r.ok) continue;
        const b = await ctx.decodeAudioData(await r.arrayBuffer());
        if (b.duration >= XFADE * 3) bufs.push(twice(b));
      }
      if (!bufs.length) return;
      trackLP = ctx.createBiquadFilter(); trackLP.type = 'lowpass'; trackLP.frequency.value = 18000;
      trackBus = ctx.createGain(); trackBus.gain.value = 0.9;
      trackLP.connect(trackBus); trackBus.connect(master);
      songs = bufs; songIdx = Math.floor(Math.random() * bufs.length);
      nextSongAt = ctx.currentTime + 4;                          // a few seconds of sea, then the first song
      player.mood.fillsOnly = true;
    } catch (e) { /* no track: the code band plays */ }
  }

  function begin() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    master = ctx.createGain(); master.gain.value = volume; master.connect(ctx.destination);
    player = Player(ctx, master);
    timer = setInterval(() => { if (ctx.state === 'running') { player.pump(ctx.currentTime + (document.hidden ? 65 : 1.5)); songPump(); } }, 100);   // 1.5 s ahead: survives a tab whose timers are slowed
    loadTrack();
    const wake = () => { if (ctx.state !== 'running') ctx.resume(); };
    for (const ev of ['pointerdown', 'pointerup', 'mousedown', 'click', 'touchend', 'keydown']) window.addEventListener(ev, wake, true);   // as static/ambience.js: caught before the page's own handlers, which in the 3D view keep a click from getting here
  }

  window.Music = {
    start(vol) { if (typeof vol === 'number' && vol >= 0) volume = Math.min(1, vol); begin(); if (master) master.gain.value = muted ? 0 : volume; },
    toggle() { begin(); muted = !muted; if (master) master.gain.setTargetAtTime(muted ? 0 : volume, ctx.currentTime, 0.05); return !muted; },
    setMood(m) {
      if (!player) return;
      if ('busy' in m) player.mood.busy = Math.max(0, Math.min(1, +m.busy || 0));
      if ('night' in m && !!m.night !== player.mood.night) {
        player.mood.night = !!m.night;
        if (trackLP) {                                            // night: the band plays on behind closed shutters
          trackLP.frequency.setTargetAtTime(m.night ? 1400 : 18000, ctx.currentTime, 1.2);
          trackBus.gain.setTargetAtTime(m.night ? 0.55 : 0.9, ctx.currentTime, 1.2);
        }
      }
    },
    source() { return songs.length ? 'track' : 'code'; },
    setRest(seconds) { restS = Math.max(0, +seconds || 0); },
    resting() { return !!songs.length && !!ctx && (ctx.currentTime < songStart || ctx.currentTime >= songEnd); },
    // the song now playing or next due, in seconds from now (start <= 0 < end: playing); null when none is known.
    // static/ambience.js keeps its sounds out of it without the page having to tell it (the page stops drawing when hidden)
    window() {
      if (!ctx || !songs.length) return null;
      const now = ctx.currentTime;
      if (now < songEnd) return { start: songStart - now, end: songEnd - now };
      return { start: nextSongAt - now, end: Infinity };       // the next song is not scheduled yet: its length is unknown
    },
    cue(inS, minRest) {                                          // the town strikes up for the fleet (VISTA_PLAN E, the music cues): never into a song, never before the sea has had a little of its rest, never later than the song was due anyway
      if (!ctx || !songs.length) return false;
      const now = ctx.currentTime;
      if (songStart > now) return false;                          // the next song is already on the clock: leave it
      const at = Math.max(now + (isFinite(inS) ? inS : 4), songEnd + (isFinite(minRest) ? minRest : 30));   // after the song now ending, and some of the sea's rest (a salute waits for a song's end and is told of a little before it)
      if (at >= nextSongAt) return false;
      nextSongAt = at; return true;
    },
    tracks() { return songs.length; },
    fill() { if (player && !this.resting()) player.fill(); },      // no drum fill out of nowhere while only the sea plays
    debug() { return ctx ? { t: ctx.currentTime, state: ctx.state, source: songs.length ? 'track' : 'code', song: songIdx, resting: this.resting(), next: +nextSongAt.toFixed(1) } : null; },   // for tools/qa/soak.py
    state() { return !ctx ? 'off' : muted ? 'muted' : ctx.state === 'running' ? 'on' : 'waiting'; },
    async render(seconds, night) {                                // the same band, rendered without speakers
      const off = new OfflineAudioContext(2, Math.ceil(seconds * 44100), 44100);
      const m = off.createGain(); m.gain.value = 0.7; m.connect(off.destination);
      const p = Player(off, m); p.mood.night = !!night;
      p.pump(seconds);
      const buf = await off.startRendering();
      return [buf.getChannelData(0), buf.getChannelData(1)];
    },
  };
})();
