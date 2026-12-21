// The student-scribe, built from primitives (original design: no hat, no hood, no mask).
// 1.5 m tall, origin at the feet, facing +Z. Indigo coat, saffron scarf, dark hair, small satchel.
import * as THREE from 'three';
import { makeToon } from './toon.js';
import { L } from './ink.js';
import { angleDiff, clamp, damp } from './util.js';

export const PALETTES = {
  player: { coat: '#35457E', scarf: '#E3AE4C', hair: '#2B2433', skin: '#D2A086', legs: '#2E2B40', bag: '#8E5B47', shoe: '#3A2F3A' },
  npc1: { coat: '#A79FC6', scarf: '#F4F2EE', hair: '#4A3A3E', skin: '#B9846A', legs: '#4D4763', bag: '#7E6A6E', shoe: '#3A2F3A' },
  npc2: { coat: '#A8D5D0', scarf: '#E07F64', hair: '#1F1B26', skin: '#E0B396', legs: '#2E3E4A', bag: '#7E6A6E', shoe: '#2E2B30' },
  npc3: { coat: '#C4583F', scarf: '#DCD7E4', hair: '#5A4636', skin: '#C99474', legs: '#3D3348', bag: '#7E6A6E', shoe: '#2E2B30' },
};

function part(geo, mat, x = 0, y = 0, z = 0) { const m = new THREE.Mesh(geo, mat); m.position.set(x, y, z); return m; }

/** returns { root, rig } ; rig holds the animated joints */
export function buildFigure(pal = PALETTES.player) {
  const M = {};
  for (const k of Object.keys(pal)) M[k] = makeToon(new THREE.Color(pal[k]), { side: THREE.FrontSide });
  const root = new THREE.Group(); root.name = 'Figure';
  const body = new THREE.Group(); root.add(body);                    // bobs while walking

  // legs (pivot at the hip)
  const legGeo = new THREE.CapsuleGeometry(0.062, 0.5, 3, 8); legGeo.translate(0, -0.31, 0);
  const shoeGeo = new THREE.BoxGeometry(0.11, 0.07, 0.19); shoeGeo.translate(0, -0.62, 0.035);
  const legs = [];
  for (const s of [-1, 1]) {
    const hip = new THREE.Group(); hip.position.set(0.085 * s, 0.655, 0);
    hip.add(part(legGeo, M.legs)); hip.add(part(shoeGeo, M.shoe));
    body.add(hip); legs.push(hip);
  }
  // coat: an A-line from shoulders to mid-thigh, plus a short skirt flare
  const coat = part(new THREE.CylinderGeometry(0.15, 0.215, 0.64, 14), M.coat, 0, 0.86, 0); body.add(coat);
  const chest = part(new THREE.SphereGeometry(0.155, 14, 10, 0, Math.PI * 2, 0, Math.PI / 2), M.coat, 0, 1.17, 0); chest.scale.set(1, 0.42, 0.86); body.add(chest);
  const torso = coat;
  // neck + head
  body.add(part(new THREE.CylinderGeometry(0.045, 0.05, 0.08, 8), M.skin, 0, 1.235, 0));
  const head = new THREE.Group(); head.position.set(0, 1.355, 0); body.add(head);
  head.add(part(new THREE.SphereGeometry(0.112, 16, 12), M.skin));
  // hair: a cap over the top and back, a fringe, and a short tail at the nape (reads as hair, not a hat)
  const hairCap = part(new THREE.SphereGeometry(0.122, 16, 10, 0, Math.PI * 2, 0, Math.PI * 0.56), M.hair, 0, 0.012, -0.012);
  hairCap.rotation.x = -0.32; head.add(hairCap);
  const fringe = part(new THREE.SphereGeometry(0.06, 10, 6), M.hair, 0.035, 0.075, 0.075); fringe.scale.set(1.5, 0.55, 0.7); head.add(fringe);
  const nape = part(new THREE.SphereGeometry(0.075, 10, 8), M.hair, 0, -0.035, -0.075); nape.scale.set(1.25, 1.05, 0.8); head.add(nape);
  // scarf: a ring at the neck and a tail that trails behind
  // fix 12-16 (art review 1): a chunkier scarf and a longer, wider tail, so the saffron reads at default zoom
  const scarf = part(new THREE.TorusGeometry(0.083, 0.055, 8, 18), M.scarf, 0, 1.215, 0); scarf.rotation.x = Math.PI / 2; body.add(scarf);
  const tail = new THREE.Group(); tail.position.set(0.05, 1.21, -0.07); body.add(tail);
  const tailGeo = new THREE.BoxGeometry(0.11, 0.4, 0.03); tailGeo.translate(0, -0.2, 0);
  tail.add(part(tailGeo, M.scarf));
  // arms (pivot at the shoulder) with hands
  const armGeo = new THREE.CapsuleGeometry(0.048, 0.38, 3, 8); armGeo.translate(0, -0.22, 0);
  const handGeo = new THREE.SphereGeometry(0.046, 8, 6); handGeo.translate(0, -0.47, 0);
  const arms = [];
  for (const s of [-1, 1]) {
    const sh = new THREE.Group(); sh.position.set(0.19 * s, 1.15, 0); sh.rotation.z = 0.09 * s;
    sh.add(part(armGeo, M.coat)); sh.add(part(handGeo, M.skin));
    body.add(sh); arms.push(sh);
  }
  // satchel on the right hip with a strap across the chest
  const bag = part(new THREE.BoxGeometry(0.06, 0.15, 0.19), M.bag, 0.235, 0.76, 0.0); body.add(bag);
  const strap = part(new THREE.BoxGeometry(0.035, 0.62, 0.02), M.bag, 0.02, 1.02, 0.152); strap.rotation.z = 0.62; body.add(strap);
  const strapB = part(new THREE.BoxGeometry(0.035, 0.62, 0.02), M.bag, 0.02, 1.02, -0.152); strapB.rotation.z = 0.62; body.add(strapB);

  root.traverse(o => { if (o.isMesh) { o.castShadow = false; o.receiveShadow = true; o.layers.set(L.INK); o.userData.isFigure = true; } });
  return { root, rig: { body, legs, arms, tail, head, torso, chest }, mats: M };
}

/** soft lavender blob + a saffron "you are here" ring (fix 12-16: was a faint indigo ring), drawn without ink */
export function makeGroundMarks() {
  const cv = document.createElement('canvas'); cv.width = cv.height = 128;
  const g = cv.getContext('2d'), grad = g.createRadialGradient(64, 64, 0, 64, 64, 64);
  grad.addColorStop(0, 'rgba(84,72,130,0.55)'); grad.addColorStop(0.55, 'rgba(84,72,130,0.28)'); grad.addColorStop(1, 'rgba(84,72,130,0)');
  g.fillStyle = grad; g.fillRect(0, 0, 128, 128);
  const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
  const blob = new THREE.Mesh(new THREE.CircleGeometry(0.42, 24), new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, toneMapped: false }));
  blob.rotation.x = -Math.PI / 2; blob.scale.set(1, 0.8, 1); blob.position.y = 0.025; blob.renderOrder = 1;
  const ring = new THREE.Mesh(new THREE.RingGeometry(0.55, 0.75, 48), new THREE.MeshBasicMaterial({ color: '#E3AE4C', transparent: true, opacity: 0.75, depthWrite: false, toneMapped: false }));
  ring.rotation.x = -Math.PI / 2; ring.position.y = 0.03; ring.renderOrder = 2;
  for (const m of [blob, ring]) { m.layers.set(L.OVERLAY); m.raycast = () => {}; }
  return { blob, ring };
}

/** Animation state for one figure. Call update(dt, speed) each frame; returns true while visibly animating. */
export class FigureAnim {
  constructor(fig) { this.fig = fig; this.phase = 0; this.amp = 0; this.t = Math.random() * 10; this.yaw = 0; this.targetYaw = 0; }
  /** moveSpeed: current horizontal speed (m/s) */
  update(dt, moveSpeed) {
    const r = this.fig.rig;
    this.t += dt;
    const walking = moveSpeed > 0.05;
    this.amp = damp(this.amp, walking ? clamp(moveSpeed / 3.0, 0.35, 1) : 0, 10, dt);
    if (walking) this.phase += moveSpeed * dt / 1.15 * Math.PI * 2 * 0.9;
    else this.phase = damp(this.phase, Math.round(this.phase / Math.PI) * Math.PI, 6, dt);
    const s = Math.sin(this.phase), a = this.amp;
    r.legs[0].rotation.x = s * 0.62 * a; r.legs[1].rotation.x = -s * 0.62 * a;
    r.arms[0].rotation.x = -s * 0.5 * a; r.arms[1].rotation.x = s * 0.42 * a;
    r.body.position.y = Math.abs(Math.cos(this.phase)) * 0.04 * a;
    r.body.rotation.x = 0.07 * a;
    // breathing (idle): chest and shoulders rise slightly
    const br = Math.sin(this.t * Math.PI * 2 / 3.4);
    r.torso.scale.set(1 + br * 0.012 * (1 - a), 1 + br * 0.008 * (1 - a), 1 + br * 0.012 * (1 - a));
    r.arms[0].rotation.z = -0.09 - br * 0.015 * (1 - a); r.arms[1].rotation.z = 0.09 + br * 0.015 * (1 - a);
    r.head.rotation.x = br * 0.02 * (1 - a);
    // scarf tail trails behind when walking, sways a little at rest
    r.tail.rotation.x = -(0.15 + 0.75 * a + Math.sin(this.phase * 2) * 0.12 * a + Math.sin(this.t * 1.7) * 0.05 * (1 - a));
    r.tail.rotation.z = Math.sin(this.t * 2.3) * 0.06;
    // turning
    const d = angleDiff(this.yaw, this.targetYaw);
    this.yaw += d * (1 - Math.exp(-11 * dt));
    this.fig.root.rotation.y = this.yaw;
    return walking || Math.abs(d) > 0.01 || a > 0.01;
  }
}
