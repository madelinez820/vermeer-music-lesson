// What makes the two people alive: she plays the notes you hear, they breathe, sway, look about and blink.
import * as THREE from "three";
const clamp = THREE.MathUtils.clamp, near = (a, b, k, dt) => a + (b - a) * (1 - Math.exp(-dt * k));
/** Moves like something with weight: eases into the move as well as out of it. */
class Spring { constructor(x = 0) { this.x = x; this.v = 0; } to(target, w, dt) { const n = Math.ceil(dt / .012), h = dt / n; for (let i = 0; i < n; i++) { this.v += (w * w * (target - this.x) - 2 * w * this.v) * h; this.x += this.v * h; } return this.x; } }
/** Slow wandering that never repeats: -1 to 1. */
const drift = (t, s) => (Math.sin(t * .61 + s) + .7 * Math.sin(t * .37 + s * 2.7) + .45 * Math.sin(t * 1.13 + s * 4.1)) / 2.15;
export const KEYS = 8;

export const bodyUniforms = (who, base) => ({
  uWho: { value: who }, uBase: { value: new THREE.Vector3(...base) }, uHip: { value: new THREE.Vector2() }, uSway: { value: new THREE.Vector3() }, uBreath: { value: 0 }, uTurn: { value: new THREE.Vector3() },
  uMoveL: { value: new THREE.Vector3() }, uMoveR: { value: new THREE.Vector3() }, uKeys: { value: Array.from({ length: KEYS }, () => new THREE.Vector2(0, 0)) }, uTap: { value: new THREE.Vector4() }, uBlink: { value: 0 }, uGaze: { value: new THREE.Vector2() }, uSmile: { value: 0 },
});

// Positions are worked out in the body's own frame: x to its left, y up, z the way it faces.
export const BODY_PARS = `varying vec3 vBody; varying vec3 vSide; uniform vec3 uFaceA; uniform vec4 uFaceB; uniform float uTime,uWho,uBreath; uniform vec3 uHead,uChest,uBase,uSway,uTurn,uMoveL,uMoveR; uniform vec2 uHip,uKeys[${KEYS}]; uniform vec4 uTap;
  vec3 toBody(vec3 v){ return vec3(v.x*uFaceB.x-v.z*uFaceB.y,v.y,v.x*uFaceB.y+v.z*uFaceB.x); }
  vec3 toRoom(vec3 v){ return vec3(v.x*uFaceB.x+v.z*uFaceB.y,v.y,-v.x*uFaceB.y+v.z*uFaceB.x); }
  float neckOf(float h){ return smoothstep(uHead.y-.17,uHead.y-.05,h); }
  vec3 turned(vec3 v,vec3 a){ vec3 c=cos(a),s=sin(a); v.zy=vec2(v.z*c.y+v.y*s.y,v.y*c.y-v.z*s.y); v.xy=vec2(v.x*c.z-v.y*s.z,v.x*s.z+v.y*c.z); v.xz=vec2(v.x*c.x-v.z*s.x,v.x*s.x+v.z*c.x); return v; }`;
export const BODY_NORMAL = `vec3 objectNormal=toRoom(turned(toBody(normal),uTurn*neckOf(position.y)));`;
export const BODY = `vec3 transformed; { vBody=toBody(position-uFaceA); vSide=toBody(normal); vec3 L=vBody; float h=position.y, ax=abs(L.x); L.y=h;
  float arm=0.;
  if(uWho<.5) arm=smoothstep(.0,.20,L.z)*smoothstep(.885,.935,h)*(1.-smoothstep(1.06,1.12,h))*max(smoothstep(.11,.16,ax),smoothstep(.125,.15,L.z));   // elbow to fingertips
  else arm=smoothstep(.02,.24,L.z)*smoothstep(.92,1.0,h)*smoothstep(.16,.22,-L.x);                                                                  // the hand that rests on the instrument stays there
  // breathing: the ribs widen, the shoulders rise
  float ribs=exp(-pow((h-uChest.y)/.17,2.)); L.xz*=1.+.020*ribs*uBreath*(1.-arm); L.y+=.0045*smoothstep(uChest.y-.25,uChest.y+.10,h)*uBreath*(1.-arm);
  // the head turns on the neck
  float n=neckOf(h); vec3 pivot=vec3(0.,uHead.y-.10,0.); L=pivot+turned(L-pivot,uTurn*n);
  // weight moves from foot to foot, and the shoulders answer
  float up=smoothstep(.75,1.40,h), tw=uSway.z*up*(1.-arm); L.xz=vec2(L.x*cos(tw)-L.z*sin(tw),L.x*sin(tw)+L.z*cos(tw));
  vec3 p=toRoom(L)+vec3(uFaceA.x,0.,uFaceA.z)+uBase; p.xz+=(uHip*smoothstep(.02,.90,h)+uSway.xy*up)*(1.-arm);
  if(uWho<.5){
    vec3 mv=L.x>0.?uMoveL:uMoveR; p+=mv*arm; float tip=smoothstep(.225,.275,L.z)*arm;
    for(int i=0;i<${KEYS};i++){ float q=(p.x-uKeys[i].x)/.0105; p.y-=tip*uKeys[i].y*exp(-q*q); }
    float hem=(1.-smoothstep(.10,.90,h)), a=atan(L.x,L.z); vec2 o=normalize(L.xz+1e-4);   // the skirt follows late, in slow folds
    p+=toRoom(vec3(o.x,0.,o.y))*hem*(.0065*sin(a*5.+uTime*.83+h*4.)+.0040*sin(a*9.-uTime*1.21+h*7.)); p.xz-=uHip*hem*.35*smoothstep(.0,.15,h);
  } else {
    float tip=smoothstep(.30,.345,L.z)*arm; vec4 f=vec4(-.34,-.315,-.29,-.268); vec4 g=(vec4(L.x)-f)/.012; p.y+=tip*dot(uTap,exp(-g*g));
    float cape=smoothstep(.15,.27,-L.z)*smoothstep(.45,.62,h)*(1.-smoothstep(1.05,1.38,h)); p+=toRoom(vec3(.3*sin(h*5.+uTime*.7),0.,1.))*cape*(.007*sin(h*6.-uTime*.95+L.x*7.)+.004*sin(uTime*1.7+L.x*13.));
  }
  transformed=p; }`;

// Eyes: the skin above slides down over them with its lashes, and the irises move inside the lids.
export const FACE_PARS = `uniform vec4 uEyeL,uEyeR,uLips; uniform float uBlink,uSmile; uniform vec2 uGaze;
  vec2 eyeAt(vec2 f,vec4 e){ vec2 d=(f-e.xy)/e.zw; float x=d.x*d.x; if(x>=1.||d.y<-1.3||d.y>3.) return f; float r=sqrt(1.-x), hi=r, lid=mix(hi,-.75*r,uBlink);
    if(d.y>lid) d.y=hi+(d.y-lid)*(3.-hi)/(3.-lid); else d+=-uGaze*(1.-clamp(dot(d,d),0.,1.));
    return e.xy+d*e.zw; }
  vec2 alive(vec2 f){ f=eyeAt(eyeAt(f,uEyeL),uEyeR); vec2 a=(f-uLips.xy)/vec2(.045,.04), b=(f-uLips.zw)/vec2(.045,.04); return f-vec2(0.,uSmile)*(exp(-dot(a,a))+exp(-dot(b,b))); }`;

class Eyes {
  constructor(u) { this.u = u; this.wait = 2; this.t = 9; this.look = 1; this.to = new THREE.Vector2(); }
  blink() { if (this.t > .3) this.t = 0; }
  frame(dt, range) {
    this.t += dt; if ((this.wait -= dt) < 0) { this.blink(); this.wait = Math.random() < .15 ? .35 : 2.2 + Math.random() * 3.6; }
    const t = this.t; this.u.uBlink.value = t < .07 ? t / .07 : t < .11 ? 1 : t < .25 ? 1 - (t - .11) / .14 : 0;
    if ((this.look -= dt) < 0) { this.look = .7 + Math.random() * 2.4; this.to.set((Math.random() * 2 - 1) * range, (Math.random() * 2 - 1) * range * .35); }
    this.u.uGaze.value.lerp(this.to, 1 - Math.exp(-dt * 28));   // eyes jump, they do not glide
  }
}

export class Life {
  constructor(woman, man, music) {
    Object.assign(this, { woman, man, music, t: 0, split: 1.49, beat: 0, glance: 0, next: 9, mood: 0, his: 4, ear: 0, seen: 0 });
    this.looking = new Spring(); this.turning = new Spring(); this.reach = [new Spring(1.358), new Spring(1.613)]; this.eyes = [new Eyes(woman), new Eyes(man)]; this.down = new Map(); this.hands = [{ x: 1.358, at: 1.358, y: 0, v: 0 }, { x: 1.613, at: 1.613, y: 0, v: 0 }];
  }
  /** Each hand goes to the notes it is about to play; the fingers over them press. */
  play(dt) {
    const m = this.music, on = !!m.samples, now = on ? m.ctx.currentTime : 0, soon = [];
    if (on) { const S = m.score.notes, t = now - m.t0; for (let i = Math.max(0, m.next - 14); i < S.length && S[i][0] < t + .42; i++) if (S[i][0] + Math.min(S[i][2], .7) > t) soon.push({ x: m.keyX(S[i][1]), t: S[i][0] - t }); }
    if (soon.length > 1) { const xs = soon.map(s => s.x), a = Math.min(...xs), b = Math.max(...xs); if (b - a > .10) this.split = near(this.split, clamp((a + b) / 2, 1.41, 1.57), 1.5, dt); }
    this.hands.forEach((h, i) => {
      const mine = soon.filter(s => (s.x < this.split) === (i === 0)), rest = h.x + .010 * drift(this.t, i * 3);
      const to = mine.length ? clamp(mine.reduce((a, s) => a + s.x, 0) / mine.length, h.x - .095, h.x + .095) : rest, was = h.at; h.at = this.reach[i].to(to, mine.length ? 15 : 4, dt); h.v = near(h.v, Math.abs(h.at - was) / Math.max(dt, .004), 12, dt);
      h.y = near(h.y, .006 + Math.min(.016, h.v * .055) + (mine.length ? 0 : .010), 14, dt);
    });
    if (this.hands[1].at - this.hands[0].at < .125) { const c = (this.hands[0].at + this.hands[1].at) / 2; this.hands[0].at = c - .0625; this.hands[1].at = c + .0625; }
    const L = this.hands[0], R = this.hands[1]; this.woman.uMoveL.value.set(L.at - L.x, .026 + L.y, -.030); this.woman.uMoveR.value.set(R.at - R.x, .026 + R.y, -.030);
    // fingers: up a touch before the note, down on it, slowly off again
    for (const [a, b, n] of m.down) { const k = `${n}:${a}`; let d = this.down.get(k); if (!d) { if (b < now) continue; this.down.set(k, d = { x: m.keyX(n), a, b, v: 0 }); } }
    for (const [k, d] of this.down) { const to = now < d.a - .10 ? 0 : now < d.a - .015 ? -.006 : now < d.b ? .013 : 0; d.v = near(d.v, to, to > 0 ? 40 : 18, dt); if (to > 0 && !d.hit) { d.hit = 1; this.beat = Math.min(1, this.beat + (d.x < 1.36 ? .55 : .12)); } if (now > d.b + .4) this.down.delete(k); }
    const live = [...this.down.values()].filter(d => Math.abs(d.v) > 1e-4).slice(-KEYS); this.woman.uKeys.value.forEach((u, i) => { const d = live[i]; if (!d) return u.set(0, 0); const h = this.hands[d.x < this.split ? 0 : 1]; u.set(clamp(d.x, h.at - .042, h.at + .042), d.v); });
    return on && soon.length > 0;
  }
  frame(dt, visitor, inside) {
    const { woman: w, man: m } = this, t = this.t += dt, playing = this.play(dt), mid = (this.hands[0].at + this.hands[1].at) / 2 - 1.486; this.beat *= Math.exp(-dt * 3.2);
    // she: rocks with the phrase, leans after her hands, looks up at him now and then
    const phrase = drift(t * 1.15, 1), e = playing ? 1 : .55; w.uBreath.value = Math.sin(t * 1.55) * .8 + .25 * Math.sin(t * .52);
    w.uHip.value.set(.011 * drift(t * .8, 5) * e, .005 * drift(t * .7, 8)); w.uSway.value.set(near(w.uSway.value.x, .020 * phrase * e + mid * .16, 3, dt), near(w.uSway.value.y, -.010 * this.beat + .010 * drift(t * .9, 2), 6, dt), near(w.uSway.value.z, .045 * drift(t * .85, 3) * e, 3, dt));
    if ((this.next -= dt) < 0) { this.glance = this.glance ? 0 : 1; this.next = this.glance ? 3.5 + Math.random() * 3 : 9 + Math.random() * 9; this.eyes[0].blink(); }
    const wt = w.uTurn.value; wt.x = this.looking.to(this.glance ? .60 + .03 * drift(t, 4) : .10 * phrase - mid * .9, 4.2, dt); wt.y = near(wt.y, (this.glance ? -.05 : .035 + .02 * drift(t, 6)) + .055 * this.beat, 7, dt); wt.z = near(wt.z, .055 * drift(t * .95, 7) + (this.glance ? .03 : 0), 2.4, dt);
    this.eyes[0].frame(dt, .10);
    // he: listens, nods a little, shifts his weight, and notices you when you come close
    const h = m.uHead.value, dx = visitor.x - h.x, dz = visitor.z - h.z, a = THREE.MathUtils.euclideanModulo(Math.atan2(dx, dz) - m.facing + Math.PI, Math.PI * 2) - Math.PI, sees = !inside && this.seen && Math.hypot(dx, dz) < 2.3 && Math.abs(a) < 1.9;
    if ((this.his -= dt) < 0) { this.his = 4 + Math.random() * 6; this.mood = Math.random() * 3 | 0; this.eyes[1].blink(); }
    const idle = [[0, .03], [.34, .09], [-.30, -.03]][this.mood], mt = m.uTurn.value;   // straight ahead, down at the music, or away
    mt.x = this.turning.to(sees ? -clamp(a, -.95, .95) + .025 * drift(t, 9) : idle[0] + .05 * drift(t, 9), 3.6, dt); mt.y = near(mt.y, (sees ? .0 : idle[1]) + .040 * this.beat + .018 * drift(t * 1.1, 10), 6, dt); mt.z = near(mt.z, .045 * drift(t * .8, 11) + (sees ? .035 : 0), 1.8, dt);
    m.uBreath.value = Math.sin(t * 1.27 + 1.1) * .85 + .2 * Math.sin(t * .44); m.uHip.value.set(.013 * drift(t * .55, 12), .008 * drift(t * .5, 13)); m.uSway.value.set(.012 * drift(t * .7, 14), .009 * drift(t * .6, 15), .035 * drift(t * .6, 16));
    m.uSmile.value = near(m.uSmile.value, sees ? .0085 : .001, 1.4, dt); this.eyes[1].frame(dt, sees ? .05 : .16);
    // his fingers keep time on the lid, one after another, for a while and then not
    this.ear = near(this.ear, playing && Math.sin(t * .21) > -.25 ? 1 : 0, 1.5, dt); const c = t * 1.55 % 2.0; m.uTap.value.set(...[0, .10, .20, .30].map(o => { const q = c - o; return q > 0 && q < .22 ? .013 * this.ear * Math.sin(q / .22 * Math.PI) : 0; }));
  }
}
