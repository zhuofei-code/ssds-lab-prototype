// Camera rig: a perspective camera orbiting a target with spherical (azimuth, elevation, distance).
// three.js axes: Y up. Azimuth is measured like THREE.Spherical.theta (atan2(x, z) of the offset).
// The default view sits at Blender (-X,-Y) = three (-X,+Z): azimuth -45 deg.
import * as THREE from 'three';
import { clamp, lerp, angleDiff, easeInOutCubic, DEG } from './util.js';

// Zoom levels. 12-16 pm (the character looked too small in the far third-person view): the play view is ~2.2x closer than the old
// default, so the 1.5 m figure is ~7 % of the screen height, and the free view follows the figure (dead zone
// below). The whole tower (the old default, 0.85: the diorama floats with sky all round) opens the game and is
// still one wheel/pinch away. Zoom factors are relative to View_Default.dist.
export const OVERVIEW_ZOOM = 0.85;
export const PLAY_ZOOM = 1.9;
export const DEFAULT_ZOOM = PLAY_ZOOM;
// follow dead zone: where the figure may move freely, as fractions of the free area's half-size from its centre
// (x: either side; up/down: above/below the centre). The camera pans only when the figure leaves it.
const DZ = { x: 0.68, xNarrow: 0.95, up: 0.22, down: 0.74 };   // xNarrow: portrait screens (phones), whose play view already spans the play area's width
const FIT_W = 0.9;             // portrait play view: the play area's width fills at most this share of the free width
const DZ_IN = 0.08;            // a recentre puts the figure this much inside the zone
const FOLLOW_RATE = 4;         // 1/s, how fast the pan catches up

export class CameraRig {
  constructor({ fov = 20, target, dist, az = -45 * DEG, el = 32 * DEG, zoom = DEFAULT_ZOOM }) {
    this.camera = new THREE.PerspectiveCamera(fov, 1, 0.5, 3000);
    this.def = { target: target.clone(), az, el, dist, zoom };
    this.limits = { az: 35 * DEG, elMin: 24 * DEG, elMax: 42 * DEG, zMin: 0.7, zMax: 3.0 };
    this.dz = { ...DZ };                                           // follow dead zone (debug.zone() can tune it)
    this.home = target.clone();                                    // play-area centre; the world sets it
    this.followOf = null;                                          // (out: Vector3) => the followed point; the world sets it
    this._fp = new THREE.Vector3();
    this.free = { target: target.clone(), az, el, zoom };
    this.cur = { target: target.clone(), az, el, dist: dist / zoom };          // what is applied to the camera
    this.mode = 'free';                                            // 'free' | 'focus' | 'exit'
    this.focusKey = null;
    this.fz = null;                                                // focus params {target, az, el, dist, zoom}
    this.inset = { right: 0, bottom: 0 }; this.insetCur = { right: 0, bottom: 0 };
    this.tw = null;                                                // active ease
    this.bounds = null;                                            // THREE.Box3 to clamp free targets
    this.pickSurface = null;                                       // (ndc) => THREE.Vector3 | null, set by the world
    this.vw = 1; this.vh = 1;
    this.moved = true;
  }

  setViewport(w, h) {
    this.vw = w; this.vh = h; this.camera.aspect = w / h; this.moved = true;
    // portrait screens see a much narrower slice at the same vertical FOV: pull the free view back a little
    this.aspectK = clamp(Math.sqrt(h / Math.max(1, w)), 1, 1.45);
    if (this.mode === 'free' && !this.tw) this.cur.dist = this.freeParams().dist;
  }
  /** true while the view is still changing (an ease, or the inset lens shift catching up) */
  isMoving() { return !!this.tw || this.following || Math.abs(this.inset.right - this.insetCur.right) > 0.5 || Math.abs(this.inset.bottom - this.insetCur.bottom) > 0.5; }
  get baseDist() { return this.def.dist * (this.aspectK || 1); }
  get fovTan() { return Math.tan(this.camera.fov * DEG / 2); }

  // ------------------------------------------------------------ free-view state
  freeParams() { const f = this.free; return { target: f.target.clone(), az: f.az, el: f.el, dist: this.baseDist / f.zoom }; }
  clampFree() {
    const f = this.free, L = this.limits, d = this.def;
    f.az = d.az + clamp(angleDiff(d.az, f.az), -L.az, L.az);
    f.el = clamp(f.el, L.elMin, L.elMax);
    f.zoom = clamp(f.zoom, L.zMin, L.zMax);
    if (this.bounds) {
      // allow the target to wander inside the terrace area (more freedom when zoomed in)
      const b = this.bounds;
      f.target.x = clamp(f.target.x, b.min.x, b.max.x);
      f.target.z = clamp(f.target.z, b.min.z, b.max.z);
    }
  }

  // ------------------------------------------------------------ easing
  /** ease cur -> to over dur seconds (to = {target, az, el, dist}); hold = seconds to stay put first (counts as moving) */
  easeTo(to, dur, done, hold = 0) {
    // a newer ease never drops a pending completion callback (the exit waits on riseTo's): it fires when this one ends
    if (!done && this.tw && this.tw.done) done = this.tw.done;
    const from = { target: this.cur.target.clone(), az: this.cur.az, el: this.cur.el, dist: this.cur.dist };
    const daz = angleDiff(from.az, to.az);
    if (dur <= 0) {
      this.cur.target.copy(to.target); this.cur.az = from.az + daz; this.cur.el = to.el; this.cur.dist = to.dist;
      this.tw = null; this.moved = true; done && done(); return;
    }
    this.tw = { from, to, daz, t: -Math.max(0, hold), dur, done };
  }
  /** 0.8 .. 1.2 s depending on how far the camera travels */
  durFor(to) {
    const c = this.cur;
    const ang = Math.abs(angleDiff(c.az, to.az)) + Math.abs(to.el - c.el);
    const zoomRatio = Math.abs(Math.log(to.dist / c.dist));
    const move = c.target.distanceTo(to.target) / Math.max(10, c.dist);
    return clamp(0.8 + 0.25 * ang + 0.15 * zoomRatio + 0.2 * move, 0.8, 1.2);
  }

  // ------------------------------------------------------------ public moves
  /** jump or ease back to the default free (play) view: the play-area centre, shifted so the figure is well inside
   *  the follow zone. dur/hold: optional, for the opening fly-in */
  recentre(instant = false, dur = 0, hold = 0) {
    this.mode = 'free'; this.focusKey = null; this.fz = null;
    this.setFreeToPlay();
    const to = this.freeParams();
    this.easeTo(to, instant ? 0 : (dur || this.durFor(to)), null, instant ? 0 : hold);
  }
  /** store the play view as the free view without moving (e.g. while a close-up is open) */
  setFreeToPlay() {
    const d = this.def, zoom = this.playZoom();
    Object.assign(this.free, { az: d.az, el: d.el, zoom });
    this.free.target = this.homeTarget(d.az, d.el, this.baseDist / zoom);
    this.clampFree();
  }
  /** zoom of the play view. Portrait screens (phones) sit further out than PLAY_ZOOM, just far enough that the play
   *  area's width (playPts, perspective-correct) fits FIT_W of the free width: at PLAY_ZOOM a phone shows ~14 m of the
   *  ~21 m between tablet 1 and tablet 5, and whatever is off-screen cannot be tapped */
  playZoom() {
    const d = this.def, a = this.freeArea();
    if (!this.playPts || !this.playPts.length || this.vw >= this.vh) return d.zoom;
    const se = Math.sin(d.el), ce = Math.cos(d.el), sa = Math.sin(d.az), ca = Math.cos(d.az);
    const K = this.vh / (FIT_W * this.fovTan * a.w);
    let need = 0;
    for (const p of this.playPts) {
      const vx = p.x - this.home.x, vy = p.y - this.home.y, vz = p.z - this.home.z;
      const across = Math.abs(vx * ca - vz * sa), nearer = vx * ce * sa + vy * se + vz * ce * ca;
      need = Math.max(need, nearer + across * K);      // camera distance at which p sits FIT_W/2 of the width off centre
    }
    return clamp(Math.min(d.zoom, this.baseDist / Math.max(1, need)), this.limits.zMin, d.zoom);
  }
  /** the whole tower, as the game opens (the fly-in to the play view starts here) */
  overview(instant = true) {
    this.mode = 'free'; this.focusKey = null; this.fz = null;
    Object.assign(this.free, { target: this.def.target.clone(), az: this.def.az, el: this.def.el, zoom: OVERVIEW_ZOOM });
    const to = this.freeParams();
    this.easeTo(to, instant ? 0 : this.durFor(to));
  }
  /** home, shifted just enough that the followed figure sits DZ_IN inside the dead zone */
  homeTarget(az, el, dist) {
    const t = this.home.clone();
    if (!this.followOf) return t;
    const s = this.zoneShift(this.followOf(this._fp), t, az, el, dist, DZ_IN);
    return t.addScaledVector(s.right, s.x).addScaledVector(s.up, s.y);
  }
  /** how far (metres along the screen's right/up at the target) the target must move so that p shows inside the
   *  dead zone shrunk by `inset`; perspective-correct for p nearer or further than the target */
  zoneShift(p, target, az, el, dist, inset = 0) {
    const a = this.freeArea();
    const halfH = dist * this.fovTan * a.h / this.vh, halfW = halfH * a.w / a.h;
    const se = Math.sin(el), ce = Math.cos(el), sa = Math.sin(az), ca = Math.cos(az);
    const right = new THREE.Vector3(ca, 0, -sa), up = new THREE.Vector3(-se * sa, ce, -se * ca);
    const dx = p.x - target.x, dy = p.y - target.y, dz = p.z - target.z;
    const depth = Math.max(1, dist - (dx * ce * sa + dy * se + dz * ce * ca));   // p's distance along the view axis
    const k = dist / depth;                                                   // screen offsets scale by this
    const x = (dx * right.x + dz * right.z) * k, y = (dx * up.x + dy * up.y + dz * up.z) * k;
    const Z = this.dz, zx = halfW * ((this.vw < this.vh ? Z.xNarrow : Z.x) - inset), zu = halfH * (Z.up - inset), zd = halfH * (Z.down - inset);
    const sx = x > zx ? (x - zx) / k : x < -zx ? (x + zx) / k : 0;
    const sy = y > zu ? (y - zu) / k : y < -zd ? (y + zd) / k : 0;
    return { x: sx, y: sy, right, up };
  }
  /** fz = {target, az, el, dist, key}; stores the free view to come back to */
  focusOn(fz, instant) {
    this.mode = 'focus'; this.focusKey = fz.key; this.fz = { ...fz, zoom: 1, baseAz: fz.az, baseEl: fz.el, touched: false };
    const to = { target: fz.target, az: fz.az, el: fz.el, dist: fz.dist };
    this.easeTo(to, instant ? 0 : this.durFor(to));
  }
  unfocus(instant) {
    this.mode = 'free'; this.focusKey = null; this.fz = null;
    const to = this.freeParams();
    this.easeTo(to, instant ? 0 : this.durFor(to));
  }
  /** used by the exit: move the look-at point (keeps az/el/dist) */
  riseTo(target, dur, done) {
    this.mode = 'exit'; this.focusKey = null; this.fz = null;
    this.free.target.copy(target);
    Object.assign(this.free, { az: this.def.az, el: this.def.el, zoom: 1 });   // a drag/zoom up there continues from this view
    const to = { target: target.clone(), az: this.def.az, el: this.def.el, dist: this.baseDist };
    this.easeTo(to, dur, done);
  }

  // ------------------------------------------------------------ input
  /** destination for the current mode; if an ease is running it is retargeted, else applied at once */
  retarget() {
    const f = this.fz;
    const to = this.mode === 'focus' && f ? { target: f.target.clone(), az: f.az, el: f.el, dist: f.dist / f.zoom } : this.freeParams();
    if (this.tw) { this.tw.to = to; this.tw.daz = angleDiff(this.tw.from.az, to.az); }
    else { this.cur.target.copy(to.target); this.cur.az = to.az; this.cur.el = to.el; this.cur.dist = to.dist; }
    this.moved = true;
  }
  rotate(dAz, dEl) {
    if (this.mode === 'focus' && this.fz) {
      const f = this.fz; f.touched = true;
      f.az = f.baseAz + clamp(angleDiff(f.baseAz, f.az + dAz), -25 * DEG, 25 * DEG);
      f.el = clamp(f.el + dEl, 6 * DEG, 45 * DEG);
    } else {
      if (this.mode === 'exit') this.mode = 'free';
      this.free.az += dAz; this.free.el += dEl; this.clampFree();
    }
    this.retarget();
  }
  /** factor > 1 zooms in. ndc = cursor in normalised device coords (zoom towards it) */
  zoomBy(factor, ndc) {
    if (this.mode === 'focus' && this.fz) {
      const f = this.fz; f.zoom = clamp(f.zoom * factor, 0.7, 1.7); f.touched = true;
      this.retarget(); return;
    }
    if (this.mode === 'exit') this.mode = 'free';
    const z0 = this.free.zoom;
    this.free.zoom = clamp(z0 * factor, this.limits.zMin, this.limits.zMax);
    if (ndc && !this.tw && this.free.zoom !== z0) {
      // keep the surface point under the cursor where it is (horizontal plane through that point)
      const hit = this.pickSurface ? this.pickSurface(ndc) : null;
      const y = hit ? hit.y : this.free.target.y;
      const before = this.groundUnder(ndc, y);
      this.cur.dist = this.baseDist / this.free.zoom; this.apply();
      const after = this.groundUnder(ndc, y);
      if (before && after) { this.free.target.x += before.x - after.x; this.free.target.z += before.z - after.z; }
    }
    this.clampFree();
    this.retarget();
  }
  groundUnder(ndc, y) {
    this.apply();
    const ray = new THREE.Raycaster(); ray.setFromCamera(ndc, this.camera);
    const p = new THREE.Vector3();
    return ray.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -y), p) ? p : null;
  }

  setInset(right, bottom) { this.inset.right = Math.max(0, right || 0); this.inset.bottom = Math.max(0, bottom || 0); this.moved = true; }

  // ------------------------------------------------------------ per frame
  /** returns true while the camera is moving */
  update(dt) {
    let moving = false;
    if (this.tw) {
      const t = this.tw; t.t = Math.min(t.dur, t.t + dt);
      const k = easeInOutCubic(Math.max(0, t.t) / t.dur);
      this.cur.target.lerpVectors(t.from.target, t.to.target, k);
      this.cur.az = t.from.az + t.daz * k;
      this.cur.el = lerp(t.from.el, t.to.el, k);
      this.cur.dist = Math.exp(lerp(Math.log(t.from.dist), Math.log(t.to.dist), k));
      moving = true;
      if (t.t >= t.dur) { this.tw = null; t.done && t.done(); }
    }
    // inset (lens shift) eases quickly
    for (const k of ['right', 'bottom']) {
      const d = this.inset[k] - this.insetCur[k];
      if (Math.abs(d) > 0.5) { this.insetCur[k] += d * (1 - Math.exp(-14 * dt)); moving = true; }
      else this.insetCur[k] = this.inset[k];
    }
    // follow the figure in the free view (not while easing): pan just enough to keep it inside the dead zone
    this.following = false;
    if (this.mode === 'free' && !this.tw && this.followOf) {
      const f = this.free, s = this.zoneShift(this.followOf(this._fp), f.target, f.az, f.el, this.baseDist / f.zoom, 0);
      if (Math.abs(s.x) > 0.004 || Math.abs(s.y) > 0.004) {
        this.following = true;
        const k = 1 - Math.exp(-FOLLOW_RATE * dt);
        f.target.addScaledVector(s.right, s.x * k).addScaledVector(s.up, s.y * k);
        this.cur.target.copy(f.target);
        moving = true;
      }
    }
    if (moving || this.moved) { this.apply(); this.moved = false; return true; }
    return false;
  }

  apply() {
    const c = this.cur, cam = this.camera;
    const ce = Math.cos(c.el);
    cam.position.set(c.target.x + c.dist * ce * Math.sin(c.az), c.target.y + c.dist * Math.sin(c.el), c.target.z + c.dist * ce * Math.cos(c.az));
    cam.up.set(0, 1, 0);
    cam.lookAt(c.target);
    cam.near = clamp(c.dist * 0.02, 0.3, 4);
    cam.far = c.dist + 1400;
    const r = this.insetCur.right, b = this.insetCur.bottom;
    if (r > 0.5 || b > 0.5) cam.setViewOffset(this.vw, this.vh, r / 2, b / 2, this.vw, this.vh);
    else cam.clearViewOffset();
    cam.updateProjectionMatrix();
    cam.updateMatrixWorld();
  }

  /** visible free area in CSS px */
  freeArea() { return { w: Math.max(80, this.vw - this.inset.right), h: Math.max(80, this.vh - this.inset.bottom) }; }

  /** distance so that a w x h (metres) rectangle fills `fill` of the free area */
  distToFrame(w, h, fill = 0.6) {
    const a = this.freeArea(), t = this.fovTan, H = this.vh;
    const dW = w * H / (2 * t * fill * a.w);
    const dH = h * H / (2 * t * fill * a.h);
    return Math.max(dW, dH);
  }

  state() {
    const c = this.cur;
    return {
      mode: this.mode, focus: this.focusKey,
      az: c.az / DEG, el: c.el / DEG, dist: c.dist,
      azFromDefault: angleDiff(this.def.az, c.az) / DEG,
      zoom: this.mode === 'free' ? this.free.zoom : (this.fz ? this.fz.zoom : 1),
      target: { x: c.target.x, y: c.target.y, z: c.target.z },
      inset: { ...this.inset }, moving: !!this.tw || !!this.following,
    };
  }
}
