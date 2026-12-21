// Small helpers shared by the world modules.
import * as THREE from 'three';

export const clamp = (v, a, b) => Math.min(b, Math.max(a, v));
export const lerp = (a, b, t) => a + (b - a) * t;
export const smoothstep = (a, b, x) => { const t = clamp((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t); };
export const easeInOutCubic = t => (t < .5 ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2);
export const easeOutCubic = t => 1 - Math.pow(1 - t, 3);
export const DEG = Math.PI / 180;

/** shortest signed angle from a to b (radians) */
export function angleDiff(a, b) {
  let d = (b - a) % (Math.PI * 2);
  if (d > Math.PI) d -= Math.PI * 2;
  if (d < -Math.PI) d += Math.PI * 2;
  return d;
}

/** frame-rate independent exponential approach */
export const damp = (cur, target, lambda, dt) => lerp(cur, target, 1 - Math.exp(-lambda * dt));

/** sRGB hex -> linear THREE.Color (three's working space) */
export function lin(hex) { return new THREE.Color(hex); }  // THREE.Color(hex) converts sRGB -> linear working space

/** linear [r,g,b] -> css rgb() string in sRGB */
export function cssOf(c) {
  const t = c.clone().convertLinearToSRGB();
  return `rgb(${Math.round(t.r * 255)},${Math.round(t.g * 255)},${Math.round(t.b * 255)})`;
}

/** A tiny tween runner that works on the world clock (so setSpeed() scales everything). */
export class Tweens {
  constructor() { this.list = new Set(); }
  add(dur, update, done, ease = easeInOutCubic) {
    const tw = { t: 0, dur: Math.max(1e-6, dur), update, done, ease, dead: false };
    if (dur <= 0) { update(1, 1); done && done(); return tw; }
    this.list.add(tw);
    return tw;
  }
  kill(tw) { if (tw) { tw.dead = true; this.list.delete(tw); } }
  tick(dt) {
    if (!this.list.size) return false;
    for (const tw of [...this.list]) {
      if (tw.dead) { this.list.delete(tw); continue; }
      tw.t = Math.min(tw.dur, tw.t + dt);
      const k = tw.t / tw.dur;
      tw.update(tw.ease(k), k);
      if (k >= 1) { this.list.delete(tw); tw.dead = true; tw.done && tw.done(); }
    }
    return true;
  }
  get busy() { return this.list.size > 0; }
  clear() { this.list.clear(); }
}

/** world-space centre of an object's bounding box */
export function boxOf(obj) { return new THREE.Box3().setFromObject(obj); }
