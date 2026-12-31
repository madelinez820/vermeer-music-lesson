// The instrument really plays: every note is a recording of a Flemish harpsichord, placed in the room.
import * as THREE from "three";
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
    this.ready = got; this.echo = ir;
  }
  async start() {
    const c = this.ctx = new AudioContext({ sampleRate: 48000 }); this.out = c.createGain(); this.out.gain.value = 0;
    this.muffle = c.createBiquadFilter(); this.muffle.type = "lowpass"; this.muffle.frequency.value = 500; this.muffle.Q.value = .3;
    this.pan = new PannerNode(c, { panningModel: "HRTF", distanceModel: "inverse", refDistance: 1.6, rolloffFactor: .8, positionX: this.at.x, positionY: this.at.y, positionZ: this.at.z });
    const verb = new ConvolverNode(c, { buffer: this.echo }); this.wet = c.createGain(); this.wet.gain.value = .34; this.bus = c.createGain();
    this.bus.connect(this.pan).connect(this.muffle); this.bus.connect(verb).connect(this.wet).connect(this.muffle);
    const lim = new DynamicsCompressorNode(c, { threshold: -8, ratio: 6 }); this.muffle.connect(this.out).connect(lim).connect(c.destination);
    const got = this.ready;
    this.samples = got; this.nums = Object.keys(got).map(Number); this.t0 = c.currentTime + .6; this.next = 0;
  }
  play(n, at, d) {
    const c = this.ctx, k = this.nums.reduce((a, b) => Math.abs(b - n) < Math.abs(a - n) ? b : a), s = this.samples[k], src = new AudioBufferSourceNode(c, { buffer: s.b, playbackRate: 2 ** ((n - s.real) / 12) }), g = c.createGain();
    g.gain.setValueAtTime(1.05, at); g.gain.setValueAtTime(1.05, at + d); g.gain.setTargetAtTime(0, at + d, .055); src.connect(g).connect(this.bus); src.start(at); src.stop(at + d + .6); this.down.push([at - .03, at + d, n]);
  }
  press(n) { if (this.samples) this.play(n, this.ctx.currentTime + .03, .8); }
  /** Broken octave: F sharp and G sharp in the bottom octave share the D and E keys. */
  key(n) { return this.keys[{ 42: 38, 44: 40 }[n] ?? n]; }
  /** Where each key lies across the instrument, in room metres. */
  measure() { for (const k of Object.values(this.keys)) { const c = new THREE.Box3().setFromObject(k); k.userData.x = (c.min.x + c.max.x) / 2; } }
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
