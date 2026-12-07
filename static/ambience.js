/* Cartagena 1600 — the sound of the town under the music: the sea, the wind, the church bell.

   Every sound is made here with the Web Audio API: nothing is downloaded, nothing is licensed.
   Sparse by rule (FX plan, docs/FX_PLAN.md): a quiet bed of sea and wind, and a bell when a turn begins.
   Anything that keeps time is timed by the audio clock, never by a JavaScript timer (studio log, 2026-12-02).

   The page calls:
     Ambience.start(vol)               begin (browsers allow sound only after a click or key; OBS needs none)
     Ambience.toggle()                 mute / unmute
     Ambience.setMood({wind, night})   wind 0..1 (the same value that moves the trees); night true/false
     Ambience.turn(opts)               a turn began: one bell stroke, far off ({news: true}: three)
     Ambience.angelus()                the evening bell: three strokes, three times
     Ambience.state()                  'off' | 'waiting' | 'on' | 'muted'
*/
(function () {
  'use strict';
  let ctx = null, master = null, muted = false, volume = 0.5;
  let windGain = null, windBand = null, seaGain = null, room = null, bellBus = null;
  let lastWind = -1, lastNight = null;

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
  function loop(buf) { const s = ctx.createBufferSource(); s.buffer = buf; s.loop = true; s.start(); return s; }
  function lfo(hz, depth, into) {                            // a slow wave, played by the audio clock
    const o = ctx.createOscillator(), g = ctx.createGain();
    o.frequency.value = hz; g.gain.value = depth; o.connect(g); g.connect(into); o.start();
  }
  function reverb(seconds) {                                  // a stone square: a decaying noise as the room
    const n = Math.floor(ctx.sampleRate * seconds), ir = ctx.createBuffer(2, n, ctx.sampleRate);
    for (let ch = 0; ch < 2; ch++) {
      const d = ir.getChannelData(ch);
      for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * Math.pow(1 - i / n, 3);
    }
    const c = ctx.createConvolver(); c.buffer = ir; return c;
  }

  function build() {
    master = ctx.createGain(); master.gain.value = muted ? 0 : volume; master.connect(ctx.destination);

    // the sea: brown noise, low, rising and falling like swell on the wall's foot (two slow waves, never in step)
    const sea = loop(noiseBuffer(6, true));
    const seaLP = ctx.createBiquadFilter(); seaLP.type = 'lowpass'; seaLP.frequency.value = 520;
    seaGain = ctx.createGain(); seaGain.gain.value = 0.16;
    sea.connect(seaLP); seaLP.connect(seaGain); seaGain.connect(master);
    lfo(0.083, 0.07, seaGain.gain); lfo(0.031, 0.04, seaGain.gain);
    lfo(0.083, 160, seaLP.frequency);                         // the break is brighter at the top of the swell

    // the wind: white noise through a band that opens with the wind
    const air = loop(noiseBuffer(5, false));
    windBand = ctx.createBiquadFilter(); windBand.type = 'bandpass'; windBand.frequency.value = 500; windBand.Q.value = 0.9;
    windGain = ctx.createGain(); windGain.gain.value = 0;
    air.connect(windBand); windBand.connect(windGain); windGain.connect(master);
    lfo(0.21, 120, windBand.frequency);                       // a whistle that wanders a little

    // the bell, heard across the town: through a lowpass (distance) and a room
    bellBus = ctx.createGain(); bellBus.gain.value = 0.32;
    const far = ctx.createBiquadFilter(); far.type = 'lowpass'; far.frequency.value = 2600;
    room = reverb(3.2);
    const wet = ctx.createGain(); wet.gain.value = 0.45;
    bellBus.connect(far); far.connect(master); far.connect(room); room.connect(wet); wet.connect(master);
  }

  // A church bell: the partials of a tuned bell (hum, prime, minor third, fifth, nominal and above), each with
  // its own decay; the low ones ring longest.  f is the strike note in Hz.
  const PARTIALS = [[0.5, 0.55, 7.0], [1.0, 0.40, 4.5], [1.19, 0.32, 3.4], [1.5, 0.20, 2.6], [2.0, 0.30, 2.2],
                    [2.51, 0.12, 1.4], [2.66, 0.10, 1.2], [3.01, 0.08, 1.0], [4.07, 0.05, 0.7]];
  function stroke(at, f, gain) {
    for (const [ratio, amp, decay] of PARTIALS) {
      const o = ctx.createOscillator(), g = ctx.createGain();
      o.frequency.value = f * ratio * (1 + (Math.random() - 0.5) * 0.002);   // a cast bell is never quite true
      g.gain.setValueAtTime(0, at);
      g.gain.linearRampToValueAtTime(amp * gain, at + 0.004);
      g.gain.exponentialRampToValueAtTime(0.0001, at + decay);
      o.connect(g); g.connect(bellBus); o.start(at); o.stop(at + decay + 0.05);
    }
  }
  function ready() { return ctx && ctx.state === 'running' && !muted; }

  function begin() {
    if (ctx) return;
    const AC = window.AudioContext || window.webkitAudioContext;
    if (!AC) return;
    ctx = new AC();
    build();
    const wake = () => { if (ctx.state !== 'running') ctx.resume(); };
    window.addEventListener('pointerdown', wake); window.addEventListener('keydown', wake);
  }

  window.Ambience = {
    start(vol) { if (typeof vol === 'number' && vol >= 0) volume = Math.min(1, vol); begin(); if (master) master.gain.value = muted ? 0 : volume; },
    toggle() { begin(); muted = !muted; if (master) master.gain.setTargetAtTime(muted ? 0 : volume, ctx.currentTime, 0.05); return !muted; },
    setMood(m) {
      if (!ctx) return;
      const now = ctx.currentTime;
      if ('wind' in m) {
        const w = Math.max(0, Math.min(1, +m.wind || 0));
        if (Math.abs(w - lastWind) > 0.02) {                  // the page calls every frame: move the sound only when the wind has
          lastWind = w;
          windGain.gain.setTargetAtTime(0.012 + 0.07 * w * w, now, 0.6);
          windBand.frequency.setTargetAtTime(380 + 700 * w, now, 0.8);
        }
      }
      if ('night' in m && !!m.night !== lastNight) {          // the sea carries further at night, the wind drops
        lastNight = !!m.night;
        seaGain.gain.setTargetAtTime(m.night ? 0.2 : 0.16, now, 2);
      }
    },
    turn(opts) {
      if (!ready()) return;
      const at = ctx.currentTime + 0.05, n = opts && opts.news ? 3 : 1;
      for (let i = 0; i < n; i++) stroke(at + i * 1.6, 196, i ? 0.8 : 1);   // G3: a big bell, the cathedral's
    },
    angelus() {
      if (!ready()) return;
      const at = ctx.currentTime + 0.05;
      for (let set = 0; set < 3; set++) for (let i = 0; i < 3; i++) stroke(at + set * 6 + i * 1.5, 262, 0.7);   // C4: a smaller bell
    },
    state() { return !ctx ? 'off' : muted ? 'muted' : ctx.state === 'running' ? 'on' : 'waiting'; },
  };
})();
