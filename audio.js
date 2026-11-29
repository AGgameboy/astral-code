(() => {
const CONFIG = {
  key: 'astral-code',
  tracks: {
    home: { bpm: 88, lead: 'sine', roots: [57, 53, 60, 55],
      chords: [[0,3,7,14],[0,4,7,11],[0,4,7,14],[0,4,7,14]],
      melody: [12,null,19,15,14,null,19,null,12,16,19,null,23,19,16,null,12,null,16,19,21,null,19,16,12,14,19,null,16,14,12,null] },
    battle: { bpm: 128, lead: 'triangle', drums: true, roots: [57, 57, 53, 55],
      chords: [[0,3,7],[0,3,7],[0,4,7],[0,4,7]],
      melody: [12,19,15,19,12,24,19,15,12,null,15,19,24,22,19,null,12,16,19,16,24,19,16,null,12,16,19,24,26,24,19,16] },
    boss: { bpm: 144, lead: 'triangle', drums: true, roots: [50, 51, 46, 45],
      chords: [[0,3,7],[0,4,7],[0,4,7],[0,4,7,10]],
      melody: [12,19,12,15,12,24,19,15,12,19,12,16,19,24,19,16,12,16,19,16,24,22,19,16,12,16,19,22,24,22,19,16] },
  },
  effects: {
    panel: [[0,'sine',520,680,.09,.18]],
    attack: [[0,'noise',5200,480,.16,.23],[.035,'triangle',380,118,.15,.15]],
    hit: [[0,'triangle',183,68,.18,.27]],
    heal: [[0,'sine',587,587,.16,.16],[.08,'sine',784,784,.18,.15],[.16,'sine',988,988,.23,.14]],
    skill: [[0,'triangle',390,740,.25,.16],[.09,'sine',980,1210,.21,.12]],
    summon: [[0,'sine',262,520,.34,.17],[.22,'triangle',660,660,.24,.13],[.33,'sine',880,1047,.28,.18]],
    rare: [[0,'sine',294,587,.37,.17],[.19,'triangle',587,587,.34,.16],[.34,'sine',740,740,.32,.16],[.44,'sine',880,880,.32,.16],[.54,'triangle',1175,1175,.41,.14]],
    victory: [[0,'triangle',523,523,.2,.16],[.13,'triangle',659,659,.18,.15],[.25,'sine',784,784,.31,.15]],
  },
};
(() => {
  'use strict';
  const settingsKey = CONFIG.key + '.audio';
  let levels = { music: 35, effects: 65 };
  try {
    const saved = JSON.parse(localStorage.getItem(settingsKey));
    for (const channel of Object.keys(levels)) {
      if (Number.isFinite(saved?.[channel])) levels[channel] = Math.max(0, Math.min(100, saved[channel]));
    }
  } catch {}

  let ctx, music, effects, noise, track, trackBus, nextBeat, step, scheduler;
  let paused = false;
  const lastEffect = new Map();
  const frequency = midi => 440 * 2 ** ((midi - 69) / 12);
  const audible = () => ctx && ctx.state === 'running' && !document.hidden;

  function unlock() {
    const AudioContext = window.AudioContext || window.webkitAudioContext;
    if (!AudioContext) return;
    try {
      if (!ctx) {
        ctx = new AudioContext();
        music = ctx.createGain();
        effects = ctx.createGain();
        music.gain.value = levels.music / 100;
        effects.gain.value = levels.effects / 100;
        music.connect(ctx.destination);
        effects.connect(ctx.destination);
        noise = ctx.createBuffer(1, Math.ceil(ctx.sampleRate * .65), ctx.sampleRate);
        const samples = noise.getChannelData(0);
        let seed = 123456;
        for (let i = 0; i < samples.length; i++) {
          seed = (Math.imul(seed, 1664525) + 1013904223) >>> 0;
          samples[i] = seed / 2147483648 - 1;
        }
      }
      if (ctx.state !== 'running') ctx.resume().then(syncMusic).catch(() => {});
      else if (!scheduler) syncMusic();
    } catch {}
  }

  function voice(bus, time, length, volume, type, from, to = from) {
    const envelope = ctx.createGain();
    envelope.connect(bus);
    envelope.gain.setValueAtTime(.001, time);
    envelope.gain.linearRampToValueAtTime(volume, time + .008);
    envelope.gain.exponentialRampToValueAtTime(.001, time + length);
    let source, filter;
    if (type === 'noise') {
      source = ctx.createBufferSource();
      source.buffer = noise;
      filter = ctx.createBiquadFilter();
      filter.type = 'lowpass';
      filter.frequency.setValueAtTime(from, time);
      filter.frequency.exponentialRampToValueAtTime(to, time + length);
      source.connect(filter).connect(envelope);
    } else {
      source = ctx.createOscillator();
      source.type = type;
      source.frequency.setValueAtTime(from, time);
      source.frequency.exponentialRampToValueAtTime(to, time + length);
      source.connect(envelope);
    }
    source.onended = () => {
      source.disconnect();
      filter?.disconnect();
      envelope.disconnect();
    };
    source.start(time);
    source.stop(time + length + .01);
  }

  function schedule() {
    if (!audible() || !trackBus) return;
    const theme = CONFIG.tracks[track];
    const beat = 60 / theme.bpm;
    if (nextBeat < ctx.currentTime - .12) nextBeat = ctx.currentTime + .025;
    while (nextBeat < ctx.currentTime + .18) {
      const position = step % 8;
      const root = theme.roots[Math.floor(step / 8) % theme.roots.length];
      const chord = theme.chords[Math.floor(step / 8) % theme.chords.length];
      const note = theme.melody[step % theme.melody.length];
      if (note !== null) voice(trackBus, nextBeat, beat * .57, .095, theme.lead, frequency(root + note));
      if (position % 2 === 0) voice(trackBus, nextBeat, beat * .88, .08, 'triangle', frequency(root - 12 + (position === 6 ? 7 : 0)));
      if (position === 0 || position === 4) {
        for (const interval of chord) voice(trackBus, nextBeat, beat * 1.8, .035, 'sine', frequency(root + interval));
      }
      if (theme.drums && position % 2 === 0) {
        if (position % 4 === 0) voice(trackBus, nextBeat, .13, .115, 'sine', 92, 41);
        else voice(trackBus, nextBeat, .07, .06, 'noise', 2500, 850);
      }
      step++;
      nextBeat += beat / 2;
    }
  }

  function syncMusic() {
    clearInterval(scheduler);
    scheduler = null;
    if (trackBus) {
      const previous = trackBus;
      previous.gain.setTargetAtTime(0, ctx.currentTime, .035);
      setTimeout(() => previous.disconnect(), 240);
      trackBus = null;
    }
    if (!audible() || paused || !track || !levels.music) return;
    trackBus = ctx.createGain();
    trackBus.connect(music);
    step = 0;
    nextBeat = ctx.currentTime + .035;
    schedule();
    scheduler = setInterval(schedule, 80);
  }

  function setTrack(name) {
    if (track === name) return;
    track = name;
    syncMusic();
  }

  function effect(name) {
    if (!ctx || document.hidden || !levels.effects) return;
    const now = ctx.currentTime;
    const cues = CONFIG.effects[name];
    if (!cues || now - (lastEffect.get(name) ?? -1) < .065) return;
    lastEffect.set(name, now);
    for (const [delay, type, start, end, length, gain] of cues) {
      voice(effects, now + .015 + delay, length, gain, type, start, end);
    }
  }

  document.addEventListener('pointerup', unlock, {capture: true, passive: true});
  document.addEventListener('keydown', unlock, {capture: true});
  document.addEventListener('visibilitychange', syncMusic);
  window.gameAudio = {
    setTrack,
    effect,
    pause(value) {
      if (paused === value) return;
      paused = value;
      syncMusic();
    },
    bind(musicInput, effectsInput) {
      for (const [channel, input] of [['music', musicInput], ['effects', effectsInput]]) {
        input.value = levels[channel];
        input.addEventListener('input', () => {
          const wasMuted = levels[channel] === 0;
          levels[channel] = Number(input.value);
          try { localStorage.setItem(settingsKey, JSON.stringify(levels)); } catch {}
          if (!ctx) return;
          const bus = channel === 'music' ? music : effects;
          bus.gain.setTargetAtTime(levels[channel] / 100, ctx.currentTime, .025);
          if (channel === 'music' && wasMuted !== (levels.music === 0)) syncMusic();
        });
      }
    },
  };
})();
})();
