// The instrument really plays: every note is a recording of a Flemish harpsichord, placed in the room.
import * as THREE from "three";
import { VIOL } from "./viol.js";
/** A plucked gut string, worked out rather than recorded: a burst of noise runs round a loop as long as the string and loses its edge on every lap. */
function gut(c, hz, ring) {
  const sr = c.sampleRate, n = sr * ring | 0, b = c.createBuffer(1, n, sr), d = b.getChannelData(0), P = sr / hz, N = Math.floor(P - .8), part = P - .5 - N, C = (1 - part) / (1 + part), loss = 10 ** (-3 / (hz * ring)), x = new Float32Array(n);
  let lp = 0, mean = 0; for (let i = 0; i < N; i++) { lp += .32 * (Math.random() * 2 - 1 - lp); x[i] = lp; mean += lp / N; }
  const pick = N * .17 | 0; for (let i = N + pick - 1; i >= 0; i--) x[i] = (i < N ? x[i] - mean : 0) - (i >= pick ? x[i - pick] - mean : 0);   // plucked a sixth of the way along
  let a1 = 0, y1 = 0, top = 0; for (let i = 0; i < n; i++) { const a = i > N ? .5 * (d[i - N] + d[i - N - 1]) * loss : 0; y1 = C * a + a1 - C * y1; a1 = a; d[i] = x[i] + y1; top = Math.max(top, Math.abs(d[i])); }
  for (let i = 0; i < n; i++) d[i] *= .8 / top * Math.min(1, i / 40) * Math.min(1, (n - i) / 4000); return b;
}
export class Music {
  constructor(at) { this.at = at; this.keys = {}; this.next = 0; this.down = []; this.on = true; }
  /** Unpack the recordings and build the room's echo while the page loads, so the click itself is instant. */
  async load() {
    this.score = await (await fetch("music/suite.json")).json(); const c = new OfflineAudioContext(2, 1, 48000);
    // a plastered room with a stone floor: early slaps off the walls, then under a second of tail
    const n = c.sampleRate * 1.3 | 0, ir = c.createBuffer(2, n, c.sampleRate);
    for (let ch = 0; ch < 2; ch++) {
      const d = ir.getChannelData(ch); let lp = 0;
      for (let i = 0; i < n; i++) { const t = i / c.sampleRate, k = .55 - .4 * Math.min(t / .8, 1); lp += k * ((Math.random() * 2 - 1) - lp); d[i] = lp * Math.exp(-6.9 * t / .85) * (t < .012 ? 0 : 1) * .5; }
      for (const [ms, g] of [[9, .5], [14, .42], [19, .36], [27, .3], [34, .22], [47, .16]]) d[(ms + ch * 1.7) * c.sampleRate / 1000 | 0] += g * (ch ? .9 : 1);
    }
    const got = {}; await Promise.all(Object.entries(this.score.samples).map(async ([k, [f, real]]) => { got[k] = { b: await c.decodeAudioData(await (await fetch("music/" + f)).arrayBuffer()), real }; }));
    this.ready = got; this.echo = ir; this.gut = [38, 43, 48, 52, 57, 62].map((n, s) => gut(c, 440 * 2 ** ((n - 69) / 12), 2.6 - s * .22));   // a bass viol, low D to high D
  }
  async start() {
    const c = this.ctx = new AudioContext({ sampleRate: 48000 }); this.out = c.createGain(); this.out.gain.value = 0;
    this.muffle = c.createBiquadFilter(); this.muffle.type = "lowpass"; this.muffle.frequency.value = 500; this.muffle.Q.value = .3;
    this.pan = new PannerNode(c, { panningModel: "HRTF", distanceModel: "inverse", refDistance: 1.6, rolloffFactor: .8, positionX: this.at.x, positionY: this.at.y, positionZ: this.at.z });
    const verb = new ConvolverNode(c, { buffer: this.echo }); this.wet = c.createGain(); this.wet.gain.value = .34; this.bus = c.createGain();
    this.bus.connect(this.pan).connect(this.muffle); this.bus.connect(verb).connect(this.wet).connect(this.muffle);
    // the viol lies on the floor, and its wooden belly favours a few low notes
    this.belly = c.createGain(); let v = this.belly; for (const [f, g, q] of [[110, 5, 1.6], [235, 4, 2], [430, 2.5, 2]]) v = v.connect(new BiquadFilterNode(c, { type: "peaking", frequency: f, gain: g, Q: q }));
    const low = new PannerNode(c, { panningModel: "HRTF", distanceModel: "inverse", refDistance: 1.6, rolloffFactor: .8, positionX: VIOL.x, positionY: VIOL.y, positionZ: VIOL.z }); v.connect(low).connect(this.muffle); v.connect(verb);
    const lim = new DynamicsCompressorNode(c, { threshold: -8, ratio: 6 }); this.muffle.connect(this.out).connect(lim).connect(c.destination);
    const got = this.ready;
    this.samples = got; this.nums = Object.keys(got).map(Number); this.t0 = c.currentTime + .6; this.next = 0;
  }
  play(n, at, d) {
    const c = this.ctx, k = this.nums.reduce((a, b) => Math.abs(b - n) < Math.abs(a - n) ? b : a), s = this.samples[k], src = new AudioBufferSourceNode(c, { buffer: s.b, playbackRate: 2 ** ((n - s.real) / 12) }), g = c.createGain();
    g.gain.setValueAtTime(1.05, at); g.gain.setValueAtTime(1.05, at + d); g.gain.setTargetAtTime(0, at + d, .055); src.connect(g).connect(this.bus); src.start(at); src.stop(at + d + .6); this.down.push([at - .03, at + d, n]);
  }
  /** Pluck one of the viol's strings. */
  pluck(s) { if (!this.samples) return; const c = this.ctx, src = new AudioBufferSourceNode(c, { buffer: this.gut[s] }), g = new GainNode(c, { gain: .9 }); src.connect(g).connect(this.belly); src.start(); if (this.last?.[s]) this.last[s].gain.setTargetAtTime(0, c.currentTime, .02); (this.last ??= [])[s] = g; }
  press(n) { if (this.samples) this.play(n, this.ctx.currentTime + .03, .8); }
  /** Broken octave: F sharp and G sharp in the bottom octave share the D and E keys. */
  key(n) { return this.keys[{ 42: 38, 44: 40 }[n] ?? n]; }
  /** Where each key lies across the instrument, in room metres. */
  measure() { for (const k of Object.values(this.keys)) { const c = new THREE.Box3().setFromObject(k); k.userData.x = (c.min.x + c.max.x) / 2; } }
  /** The middle of the keyboard. */
  middle() { const b = new THREE.Box3(); for (const k of Object.values(this.keys)) b.expandByObject(k); return b.getCenter(new THREE.Vector3()); }
  keyX(n) { return this.key(n)?.userData.x ?? 1.49; }
  frame(camera, muffle, level, dt) {
    if (!this.samples) return;
    const c = this.ctx, now = c.currentTime, S = this.score, l = c.listener, p = camera.getWorldPosition(new THREE.Vector3()), f = camera.getWorldDirection(new THREE.Vector3());
    if (l.positionX) { l.positionX.value = p.x; l.positionY.value = p.y; l.positionZ.value = p.z; l.forwardX.value = f.x; l.forwardY.value = f.y; l.forwardZ.value = f.z; l.upY.value = 1; l.upZ.value = 0; }
    this.muffle.frequency.setTargetAtTime(muffle, now, .35); this.out.gain.setTargetAtTime(this.on ? level : 0, now, this.on ? .5 : .08);   // switched off, she plays on in silence
    while (this.next < S.notes.length && this.t0 + S.notes[this.next][0] < now + .18) {
      const [t, n, d] = S.notes[this.next++]; this.play(n, Math.max(now, this.t0 + t), d);
    }
    if (this.next >= S.notes.length && now > this.t0 + S.length) { this.t0 = now + 1; this.next = 0; }
    this.down = this.down.filter(q => q[1] > now - .1);
    const held = new Set(this.down.filter(q => q[0] <= now && q[1] > now).map(q => this.key(q[2])));
    for (const k of Object.values(this.keys)) { const to = held.has(k) ? 1 : 0; k.userData.d = (k.userData.d ?? 0) + (to - (k.userData.d ?? 0)) * Math.min(1, dt * (to ? 45 : 28)); k.position.y = -.0065 * k.userData.d; }
    return held.size;
  }
}
