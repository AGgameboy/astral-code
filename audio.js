(() => {
const CONFIG = {
  key: 'astral-code',
  tracks: {
    home: { bpm: 88, lead: 'sine', roots: [57, 53, 60, 55],
      chords: [[0,3,7,14],[0,4,7,11],[0,4,7,14],[0,4,7,14]],
      melody: [12,null,19,15,14,null,19,null,12,16,19,null,23,19,16,null,12,null,16,19,21,null,19,16,12,14,19,null,16,14,12,null] },
    quests: { bpm: 94, lead: 'triangle', roots: [52, 55, 57, 54],
      chords: [[0,3,7],[0,4,7],[0,3,7],[0,3,7]],
      melody: [12,null,15,19,24,null,19,15,12,16,null,19,24,19,16,null,12,15,19,null,22,24,19,15,12,15,null,19,24,22,19,null] },
    summonHall: { bpm: 72, lead: 'sine', roots: [60, 57, 53, 55],
      chords: [[0,4,7,11],[0,3,7,14],[0,4,7,11],[0,4,7,14]],
      melody: [19,null,23,null,24,28,null,23,19,24,null,27,31,null,27,24,12,19,23,null,24,28,23,null,19,24,26,null,31,26,null,19] },
    event: { bpm: 152, lead: 'triangle', drums: true, roots: [48, 51, 46, 47],
      chords: [[0,3,7],[0,4,7],[0,4,7],[0,3,6]],
      melody: [12,15,19,24,22,19,15,19,12,16,19,24,19,26,24,19,12,19,16,19,28,26,24,19,12,15,18,24,27,24,18,15] },
    results: { bpm: 78, lead: 'sine', roots: [55, 60, 52, 57],
      chords: [[0,4,7],[0,4,7,11],[0,3,7],[0,3,7,14]],
      melody: [12,null,16,null,19,24,null,19,12,null,16,19,23,null,19,null,12,15,19,null,24,null,19,15,12,null,19,22,null,24,19,null] },
    battle: { bpm: 128, lead: 'triangle', drums: true, roots: [57, 57, 53, 55],
      chords: [[0,3,7],[0,3,7],[0,4,7],[0,4,7]],
      melody: [12,19,15,19,12,24,19,15,12,null,15,19,24,22,19,null,12,16,19,16,24,19,16,null,12,16,19,24,26,24,19,16] },
    boss: { bpm: 144, lead: 'triangle', drums: true, roots: [50, 51, 46, 45],
      chords: [[0,3,7],[0,4,7],[0,4,7],[0,4,7,10]],
      melody: [12,19,12,15,12,24,19,15,12,19,12,16,19,24,19,16,12,16,19,16,24,22,19,16,12,16,19,22,24,22,19,16] },
  },
  effects: {
    panelMove: [[0,'noise',2300,650,.047,.065]],
    panelCollect: [[0,'noise',1600,520,.035,.045]],
    forecastNormal: [[0,'triangle',178,105,.086,.125],[0,'noise',1100,460,.029,.036]],
    forecastStrong: [[0,'triangle',152,82,.102,.125],[0,'sine',83,58,.092,.045],[0,'noise',1000,440,.031,.032]],
    forecastHeal: [[0,'sine',330,275,.077,.088],[.008,'sine',440,392,.062,.025]],
    attack: [[0,'noise',5200,480,.16,.23],[.035,'triangle',380,118,.15,.15]],
    hit: [[0,'triangle',183,68,.18,.27]],
    heal: [[0,'sine',587,587,.16,.16],[.08,'sine',784,784,.18,.15],[.16,'sine',988,988,.23,.14]],
    skill0: [[0,'noise',4400,600,.19,.22],[.04,'triangle',340,110,.23,.20]],
    skill1: [[0,'sine',440,740,.25,.16],[.11,'sine',880,523,.30,.14]],
    skill2: [[0,'noise',2600,6400,.10,.17],[.09,'triangle',980,610,.19,.13]],
    skill3: [[0,'sine',523,523,.23,.16],[.07,'triangle',784,784,.33,.13],[.14,'sine',1047,1047,.40,.13]],
    skill4: [[0,'triangle',260,82,.28,.22],[.09,'sine',370,140,.31,.14]],
    skill5: [[0,'square',160,240,.11,.10],[.1,'triangle',420,720,.19,.14],[.2,'sine',960,960,.12,.12]],
    guard: [[0,'triangle',340,460,.13,.15],[.1,'sine',690,690,.16,.12]],
    combo: [[0,'triangle',540,700,.09,.14],[.075,'sine',870,1100,.14,.13]],
    switch: [[0,'sine',360,520,.075,.15]],
    battleStart: [[0,'triangle',170,220,.16,.17],[.13,'triangle',330,440,.18,.16]],
    defeat: [[0,'triangle',392,330,.24,.17],[.2,'sine',262,196,.37,.16]],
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
      else if (scheduler == null && !trackBus) syncMusic();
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
    scheduler = null;
    if (!trackBus) return;
    if (!audible()) {
      syncMusic();
      return;
    }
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
    // Wake when the next note enters the existing 180 ms lookahead.
    scheduler = setTimeout(schedule, Math.max(10, Math.ceil((nextBeat - ctx.currentTime - .18) * 1000)));
  }

  function syncMusic() {
    clearTimeout(scheduler);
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
  }

  function setTrack(name) {
    if (track === name) return;
    track = name;
    syncMusic();
  }

  function effect(name, forecastCount = 1) {
    if (!ctx || document.hidden || !levels.effects) return;
    const now = ctx.currentTime;
    const cues = CONFIG.effects[name];
    const forecast = name.startsWith('forecast');
    const cooldownKey = forecast ? 'forecast' : name;
    if (!cues || now - (lastEffect.get(cooldownKey) ?? -1) < .065) return;
    lastEffect.set(cooldownKey, now);
    const pitch = forecast ? 2 ** (Math.min(5, Math.max(0, forecastCount - 1)) / 12) : 1;
    for (const [delay, type, start, end, length, gain] of cues) {
      voice(effects, now + .015 + delay, length, gain, type, start * pitch, end * pitch);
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
