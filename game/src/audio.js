// Synthesised cockpit / engine audio (no samples)
export class Sound {
  constructor() { this.on = true; }
  init() {
    if (this.c) { this.c.resume(); return; } const A = window.AudioContext || window.webkitAudioContext; if (!A) return; const c = this.c = new A(), n = c.sampleRate * 3, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { const w = Math.random() * 2 - 1; l = l * .97 + w * .03; d[i] = w * .35 + l * 2.2; } for (let i = 0; i < 2000; i++) { const k = i / 2000; d[i] = d[i] * k + d[n - 2000 + i] * (1 - k); }
    const out = this.out = c.createGain(); out.gain.value = .0; const cp = c.createDynamicsCompressor(); out.connect(cp); cp.connect(c.destination); const nz = (type, f, q) => { const s = c.createBufferSource(); s.buffer = b; s.loop = true; s.loopEnd = 3 - 2000 / c.sampleRate; const fl = c.createBiquadFilter(); fl.type = type; fl.frequency.value = f; fl.Q.value = q; const g = c.createGain(); g.gain.value = 0; s.connect(fl); fl.connect(g); g.connect(out); s.start(0, Math.random()); return { f: fl.frequency, g: g.gain }; };
    this.jet = nz('lowpass', 400, .4); this.ab = nz('lowpass', 140, 1.2); this.wind = nz('bandpass', 900, .5); this.roll = nz('lowpass', 90, 2);
    const o = c.createOscillator(), o2 = c.createOscillator(), g = c.createGain(); o.type = 'sawtooth'; o2.type = 'sine'; g.gain.value = 0; const lp = c.createBiquadFilter(); lp.type = 'bandpass'; lp.frequency.value = 2400; lp.Q.value = 3; o.connect(lp); o2.connect(lp); lp.connect(g); g.connect(out); o.start(); o2.start(); this.wh = { o: o.frequency, o2: o2.frequency, g: g.gain }; this.last = 0;
  }
  mute(m) { this.on = !m; if (this.c) this.out.gain.setTargetAtTime(0, this.c.currentTime, .05); }
  beep(f, d = .09, v = .16, type = 'square') { if (!this.c || !this.on) return; const c = this.c, t = c.currentTime, o = c.createOscillator(), g = c.createGain(); o.type = type; o.frequency.value = f; g.gain.setValueAtTime(v, t); g.gain.setTargetAtTime(0, t + d, .012); o.connect(g); g.connect(this.c.destination); o.start(t); o.stop(t + d + .1); }
  boom(v = 1) { if (!this.c || !this.on) return; const c = this.c, t = c.currentTime, s = c.createBufferSource(), n = c.sampleRate * 1.6 | 0, b = c.createBuffer(1, n, c.sampleRate), d = b.getChannelData(0); let l = 0; for (let i = 0; i < n; i++) { l = l * .96 + (Math.random() * 2 - 1) * .04; d[i] = l * 8 * Math.exp(-i / n * 5); } s.buffer = b; const g = c.createGain(); g.gain.value = v; s.connect(g); g.connect(c.destination); s.start(t); }
  update(f, inside) {
    if (!this.c) return; const t = this.c.currentTime, s = (p, v) => p.setTargetAtTime(v, t, .08), r = Math.max(0, Math.min(1, f.rpm)), k = inside ? .55 : 1, q = Math.min(1, f.qbar / 45000);
    s(this.out.gain, this.on ? .55 : 0); s(this.jet.g, (.06 + .30 * r * r) * k); s(this.jet.f, (220 + 1500 * r) * (inside ? .5 : 1)); s(this.ab.g, f.ab * 1.1 * k); s(this.ab.f, 110 + 70 * f.ab); s(this.wind.g, q * (inside ? .55 : .35) + (f.buffet || 0) * .4 + f.sb * q * .4); s(this.wind.f, 500 + 1400 * q); s(this.roll.g, f.wow ? Math.min(.9, f.gs / 60) : 0); s(this.wh.o, 900 + 2600 * r); s(this.wh.o2, 1500 + 3300 * r); s(this.wh.g, (.012 + .022 * (1 - q)) * k);
  }
}
