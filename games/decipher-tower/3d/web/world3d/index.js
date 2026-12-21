// Decipher Tower 3D world (floor 1). Implements the World interface from PLAN.md.
//   export async function createWorld(opts) -> world
// three.js axes: Y up. Blender (x, y, z) arrives as (x, z, -y).
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';
import { Post, L } from './ink.js';
import { makeToon, makeBandLights, makeCloudMaterial, HAZE, CUT } from './toon.js';
import { makeSkyTexture } from './sky.js';
import { CameraRig } from './camera.js';
import { NavGrid } from './nav.js';
import { buildFigure, FigureAnim, makeGroundMarks, PALETTES } from './character.js';
import { TabletFace, StoneFace, PlaqueFace } from './faces.js';
import { Overlay, injectCSS, releaseCSS } from './overlay.js';
import { Tweens, clamp, angleDiff, DEG, damp, easeInOutCubic } from './util.js';

const KEYS = ['T1', 'T2', 'T3', 'T4', 'T5', 'stone', 'door', 'lamp'];
const NODE = { T1: 'T1', T2: 'T2', T3: 'T3', T4: 'T4', T5: 'T5', stone: 'Stone', door: 'Door', lamp: 'Lamp' };
const SPOT = { T1: 'Spot_T1', T2: 'Spot_T2', T3: 'Spot_T3', T4: 'Spot_T4', T5: 'Spot_T5', stone: 'Spot_Stone', door: 'Spot_Door', lamp: 'Spot_Lamp' };
const FACE = { T1: 'T1_Face', T2: 'T2_Face', T3: 'T3_Face', T4: 'T4_Face', T5: 'T5_Face', stone: 'Stone_Face', door: 'Door_Plaque' };
const REQUIRED = ['T1', 'T2', 'T3', 'T4', 'T5', 'T1_Face', 'T2_Face', 'T3_Face', 'T4_Face', 'T5_Face', 'Stone', 'Stone_Face', 'Door', 'Door_L', 'Door_R',
  'Door_Plaque', 'Lamp', 'Lamp_Glass', 'Lamp_Light', 'Lamp_Pool', 'Spot_T1', 'Spot_T2', 'Spot_T3', 'Spot_T4', 'Spot_T5', 'Spot_Stone', 'Spot_Door',
  'Spot_Lamp', 'Start', 'Exit', 'Walk', 'WalkLocked', 'Sun_Dir', 'View_Default'];

const WALK_SPEED = 3.3;          // m/s
// door close-up (fix 12-16, art review 2): turned toward the lit -X pylon side (negative = toward -X here) and raised,
// so it shows lit floor and a lit pylon next to the shaded bay. The plaque stays at least DOOR_PLAQUE_PX wide on screen
// (about 210 px on a 1440x900 desktop: the playtest wants > 200 px) and the 30 deg look-down shortens the wall enough
// for the whole arch, both leaves, the handles and the threshold to fit under it. Tuned with test/fix/quick.cjs.
const DOOR_TURN = -16, DOOR_EL = 30, DOOR_PLAQUE_PX = 195;
const MIN_DPR = 1.5;             // render scale floor (fix 12-16)
const CHAR_H = 1.5;
// opening (12-16 pm): the whole tower for FLY_HOLD s, then a FLY_DUR s ease down to the play view (camera.js PLAY_ZOOM)
const FLY_HOLD = 0.7, FLY_DUR = 2.6;
const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
const sleep = ms => new Promise(r => setTimeout(r, ms));

export async function createWorld(opts = {}) {
  const o = Object.assign({ fontFamily: 'JB', labels: {}, reducedMotion: false, startAt: 'start', onPick() {}, onGround() {}, onExit() {} }, opts);
  if (!o.container) throw new Error('createWorld: opts.container is required');
  if (!o.glb) throw new Error('createWorld: opts.glb (ArrayBuffer) is required');
  injectCSS();
  const container = o.container;
  if (getComputedStyle(container).position === 'static') container.style.position = 'relative';
  const wrap = document.createElement('div'); wrap.className = 'w3-wrap';
  const canvas = document.createElement('canvas'); canvas.className = 'w3-canvas';
  wrap.appendChild(canvas); container.appendChild(wrap);
  let renderer;
  try {
    renderer = new THREE.WebGLRenderer({ canvas, antialias: false, alpha: false, stencil: false, powerPreference: 'high-performance' });
    if (!renderer.capabilities.isWebGL2) throw new Error('WebGL2 required');
  } catch (e) { wrap.remove(); releaseCSS(); throw e; }
  try {
    return await build();
  } catch (e) {
    try { renderer.dispose(); } catch (_) { /* ignore */ }
    wrap.remove(); releaseCSS();
    throw e;
  }

  async function build() {
    renderer.outputColorSpace = THREE.SRGBColorSpace;
    renderer.toneMapping = THREE.NoToneMapping;
    renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false;
    const overlay = new Overlay(wrap, o.fontFamily);
    const scene = new THREE.Scene();
    scene.background = makeSkyTexture();
    const tweens = new Tweens();
    let speed = 1;
    const reduce = () => !!o.reducedMotion;

    // ---------------------------------------------------------------- load
    const gltf = await new GLTFLoader().parseAsync(o.glb, '');
    const root = gltf.scene; root.name = 'Floor1';
    scene.add(root);
    root.updateMatrixWorld(true);
    const byName = {};
    root.traverse(n => { if (n.name && !(n.name in byName)) byName[n.name] = n; });
    const node = n => byName[n] || null;
    const missing = REQUIRED.filter(n => !byName[n]);
    if (missing.length) console.warn('[world3d] floor1.glb is missing nodes:', missing.join(', '));
    const wpos = (n, out = V()) => (node(n) ? node(n).getWorldPosition(out) : null);
    const meshesUnder = n => { const out = []; if (n) n.traverse(c => { if (c.isMesh) out.push(c); }); return out; };
    const setOf = n => { const s = new Set(); if (n) n.traverse(c => s.add(c)); return s; };

    // ---------------------------------------------------------------- sun direction, scene centre
    const sunDir = (wpos('Sun_Dir') || V(-3.5, 9, -2.5)).normalize();
    const walkMeshes = meshesUnder(node('Walk')), lockedMeshes = meshesUnder(node('WalkLocked'));
    const walkSet = new Set([...walkMeshes, ...lockedMeshes]);
    const farSet = setOf(node('Far')), upperSet = setOf(node('Upper')), doorSet = setOf(node('Door')), stoneSet = setOf(node('Stone'));
    const startPos = wpos('Start') || V();
    const viewTarget = wpos('View_Default') || V();
    const viewDist = (node('View_Default') && Number(node('View_Default').userData.dist)) || 110;
    const floorY = startPos.y;

    // ---------------------------------------------------------------- materials
    const faceMeshes = {};                         // key -> mesh
    for (const k of Object.keys(FACE)) faceMeshes[k] = node(FACE[k]);
    const faceSet = new Set(Object.values(faceMeshes).filter(Boolean));
    const toonCache = new Map();
    const lampGlass = [], banners = [];
    let lampPool = node('Lamp_Pool');
    const isCloud = m => /^Cloud/i.test(m.name) || (m.parent && /^Cloud/i.test(m.parent.name)) || (m.material && /^Cloud/i.test(m.material.name || ''));
    const allMeshes = [];
    root.traverse(m => { if (m.isMesh) allMeshes.push(m); });
    const cloudMat = makeCloudMaterial(sunDir);
    for (const m of allMeshes) {
      const old = m.material, mname = (old && old.name) || '';
      const far = farSet.has(m), upper = upperSet.has(m);
      m.castShadow = false; m.receiveShadow = false;
      if (walkSet.has(m)) { m.visible = false; m.layers.set(L.OVERLAY); continue; }
      if (faceSet.has(m)) { m.layers.set(L.INK); continue; }        // material set by the faces below
      if (m === lampPool || mname === 'LampPool') { lampPool = m; m.layers.set(L.OVERLAY); continue; }
      if (isCloud(m)) { m.material = cloudMat; m.layers.set(L.CLOUD); m.raycast = () => {}; continue; }
      let mat;
      if (mname === 'LampGlass' || m.name === 'Lamp_Glass') {
        mat = makeToon(old.color.clone(), { emissive: new THREE.Color('#FFB24A'), cut: true });
        mat.emissiveIntensity = 0; lampGlass.push(mat);
      } else {
        // the door's saffron (sun disc, ring handles) sits in the shade band, where plain Saffron turns muddy ochre:
        // give only those meshes a saffron glow (fix 12-16, art review 2). The shared Saffron material is untouched.
        // Final check 12-16: the stone's gem faces the same shaded chamfer direction and turned the same muddy
        // ochre (#A6793F) in the stone close-up, so it gets the same treatment.
        const doorSaffron = (doorSet.has(m) || stoneSet.has(m)) && mname === 'Saffron';
        const key = (old ? old.uuid : 'none') + (far ? ':far' : '') + (doorSaffron ? ':door' : '');
        mat = toonCache.get(key);
        if (!mat) {
          mat = makeToon(old && old.color ? old.color.clone() : new THREE.Color('#F4F2EE'), { map: (old && old.map) || null, vertexColors: !!(old && old.vertexColors), extra: far ? 0.22 : 0, cut: true, emissive: doorSaffron ? new THREE.Color('#E3AE4C') : 0x000000 });
          if (doorSaffron) mat.emissiveIntensity = 0.5;
          mat.name = mname; toonCache.set(key, mat);
        }
      }
      m.material = mat;
      m.layers.set(far || upper ? L.FAR : L.INK);
      m.castShadow = !far; m.receiveShadow = !far;
      if (/^Banner/.test(m.name) || (m.parent && /^Banner/.test(m.parent.name))) banners.push(m);
    }

    // ---------------------------------------------------------------- lights
    const { amb, sun } = makeBandLights();
    scene.add(amb, sun, sun.target);
    const walkBox = new THREE.Box3();
    for (const m of walkSet) walkBox.expandByObject(m);
    if (walkBox.isEmpty()) walkBox.setFromCenterAndSize(viewTarget, V(40, 4, 40));
    const sceneBox = new THREE.Box3();
    for (const m of allMeshes) if (!farSet.has(m) && m.visible && !isCloud(m)) sceneBox.expandByObject(m);
    {
      const c = walkBox.getCenter(V());
      sun.position.copy(c).addScaledVector(sunDir, 160); sun.target.position.copy(c);
      sun.castShadow = true;
      sun.shadow.mapSize.set(2048, 2048);
      const cam = new THREE.PerspectiveCamera(); cam.position.copy(sun.position); cam.lookAt(c); cam.updateMatrixWorld();
      const view = cam.matrixWorldInverse;
      const rb = walkBox.clone(); rb.min.x -= 6; rb.min.z -= 6; rb.max.x += 6; rb.max.z += 6; rb.min.y -= 1; rb.max.y += 9;
      const lo = V(Infinity, Infinity, Infinity), hi = V(-Infinity, -Infinity, -Infinity), p = V();
      for (let i = 0; i < 8; i++) {
        p.set(i & 1 ? rb.max.x : rb.min.x, i & 2 ? rb.max.y : rb.min.y, i & 4 ? rb.max.z : rb.min.z).applyMatrix4(view);
        lo.min(p); hi.max(p);
      }
      let zNear = Infinity, zFar = -Infinity;
      const sb = sceneBox.isEmpty() ? rb : sceneBox;
      for (let i = 0; i < 8; i++) {
        p.set(i & 1 ? sb.max.x : sb.min.x, i & 2 ? sb.max.y : sb.min.y, i & 4 ? sb.max.z : sb.min.z).applyMatrix4(view);
        zNear = Math.min(zNear, -p.z); zFar = Math.max(zFar, -p.z);
      }
      Object.assign(sun.shadow.camera, { left: lo.x, right: hi.x, bottom: lo.y, top: hi.y, near: Math.max(0.5, zNear - 2), far: zFar + 2 });
      sun.shadow.camera.updateProjectionMatrix();
      sun.shadow.bias = -0.0004; sun.shadow.normalBias = 0.04; sun.shadow.radius = 0.8;   // fix 12-16: crisper toon shadow edges
    }
    HAZE.uHazeCenter.value.set(walkBox.getCenter(V()).x, floorY, walkBox.getCenter(V()).z);

    // lamp: point light (always in the scene so shaders compile once) + floor pool
    // fix 12-16 (art review 8): shorter reach and half the strength, so the lit lamp no longer washes the T1/T2 close-ups peach
    const lampLight = new THREE.PointLight('#FFB65C', 0, 5, 2);
    lampLight.position.copy(wpos('Lamp_Light') || V());
    scene.add(lampLight);
    if (lampPool) {
      const cv = document.createElement('canvas'); cv.width = cv.height = 256;
      const g = cv.getContext('2d'), gr = g.createRadialGradient(128, 128, 0, 128, 128, 128);
      gr.addColorStop(0, 'rgba(236,166,72,0.62)'); gr.addColorStop(0.35, 'rgba(236,170,80,0.36)'); gr.addColorStop(0.7, 'rgba(240,180,96,0.12)'); gr.addColorStop(1, 'rgba(240,184,100,0)');
      g.fillStyle = gr; g.fillRect(0, 0, 256, 256);
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
      // the disc UVs may vary; map by local position instead so the gradient is always centred
      lampPool.geometry.computeBoundingBox();
      const bb = lampPool.geometry.boundingBox, pos = lampPool.geometry.attributes.position, uv = new Float32Array(pos.count * 2);
      const sx = bb.max.x - bb.min.x, sz = bb.max.z - bb.min.z, useZ = sz > (bb.max.y - bb.min.y);
      for (let i = 0; i < pos.count; i++) {
        uv[i * 2] = (pos.getX(i) - bb.min.x) / (sx || 1);
        uv[i * 2 + 1] = useZ ? (pos.getZ(i) - bb.min.z) / (sz || 1) : (pos.getY(i) - bb.min.y) / ((bb.max.y - bb.min.y) || 1);
      }
      lampPool.geometry.setAttribute('uv', new THREE.BufferAttribute(uv, 2));
      // CONTRACT asks for an additive glow, but additive light vanishes on the near-white floor (#F4F2EE clips to
      // white), so the pool is a warm saffron tint with normal blending; the halo sprite below is additive.
      lampPool.material = new THREE.MeshBasicMaterial({ map: tex, transparent: true, depthWrite: false, opacity: 0, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -4 });
      lampPool.visible = false; lampPool.renderOrder = 3; lampPool.raycast = () => {};
    }
    let lampHalo = null;
    if (node('Lamp_Light')) {
      const cv = document.createElement('canvas'); cv.width = cv.height = 128;
      const g = cv.getContext('2d'), gr = g.createRadialGradient(64, 64, 0, 64, 64, 64);
      gr.addColorStop(0, 'rgba(255,220,150,0.95)'); gr.addColorStop(0.25, 'rgba(255,190,100,0.45)'); gr.addColorStop(1, 'rgba(255,170,80,0)');
      g.fillStyle = gr; g.fillRect(0, 0, 128, 128);
      const tex = new THREE.CanvasTexture(cv); tex.colorSpace = THREE.SRGBColorSpace;
      lampHalo = new THREE.Sprite(new THREE.SpriteMaterial({ map: tex, blending: THREE.AdditiveBlending, depthWrite: false, transparent: true, opacity: 0, toneMapped: false }));
      lampHalo.position.copy(lampLight.position); lampHalo.scale.setScalar(2.6); lampHalo.visible = false;
      lampHalo.layers.set(L.OVERLAY); lampHalo.raycast = () => {}; lampHalo.renderOrder = 4;
      scene.add(lampHalo);
    }

    // ---------------------------------------------------------------- faces
    if (document.fonts && document.fonts.load) {
      try { await Promise.race([document.fonts.load(`500 48px "${o.fontFamily}"`), sleep(1500)]); } catch (_) { /* ignore */ }
    }
    const tabs = {}, faceTex = [];
    for (let n = 1; n <= 5; n++) {
      const k = 'T' + n, t = new TabletFace(renderer, n, o.fontFamily); tabs[k] = t; faceTex.push(t);
      if (faceMeshes[k]) faceMeshes[k].material = t.material();
      t.draw();
    }
    const stoneTex = new StoneFace(renderer, o.fontFamily); faceTex.push(stoneTex);
    if (faceMeshes.stone) faceMeshes.stone.material = stoneTex.material();
    stoneTex.draw();
    const plaqueTex = new PlaqueFace(renderer, o.fontFamily); faceTex.push(plaqueTex);
    if (faceMeshes.door) faceMeshes.door.material = plaqueTex.material();
    plaqueTex.draw();
    const redrawFaces = () => { for (const f of faceTex) f.draw(); request(); };
    if (document.fonts) document.fonts.addEventListener('loadingdone', redrawFaces);

    // face geometry for framing
    function faceInfo(mesh) {
      if (!mesh) return null;
      mesh.updateWorldMatrix(true, false);
      const g = mesh.geometry, pos = g.attributes.position, pts = [];
      for (let i = 0; i < pos.count; i++) pts.push(V().fromBufferAttribute(pos, i).applyMatrix4(mesh.matrixWorld));
      let n;
      if (g.attributes.normal) n = V().fromBufferAttribute(g.attributes.normal, 0).transformDirection(mesh.matrixWorld);
      else n = V().subVectors(pts[1], pts[0]).cross(V().subVectors(pts[2], pts[0])).normalize();
      const up = V(0, 1, 0), right = V().crossVectors(up, n).normalize();
      const c = V(); for (const p of pts) c.add(p); c.multiplyScalar(1 / pts.length);
      let r0 = Infinity, r1 = -Infinity, u0 = Infinity, u1 = -Infinity;
      for (const p of pts) { const d = V().subVectors(p, c); const r = d.dot(right), u = d.dot(up); r0 = Math.min(r0, r); r1 = Math.max(r1, r); u0 = Math.min(u0, u); u1 = Math.max(u1, u); }
      return { center: c, normal: n, right, up, w: r1 - r0, h: u1 - u0, bottom: c.y + u0 };
    }
    const faces = {};
    for (const k of Object.keys(FACE)) faces[k] = faceInfo(faceMeshes[k]);

    // ---------------------------------------------------------------- interactive objects
    const pickRoots = {}, pickMeshes = {};
    for (const k of KEYS) {
      const n = node(NODE[k]); pickRoots[k] = n; pickMeshes[k] = [];
      if (!n) continue;
      n.traverse(c => { if (c.isMesh && !walkSet.has(c) && c !== lampPool) { c.userData.pick = k; pickMeshes[k].push(c); } });
    }
    const objBox = {};
    for (const k of KEYS) { const b = new THREE.Box3(); for (const m of pickMeshes[k]) b.expandByObject(m); objBox[k] = b; }
    const spots = {};
    for (const k of KEYS) spots[k] = wpos(SPOT[k]);
    const exitPos = wpos('Exit'), landing2 = wpos('Landing2');

    // ---------------------------------------------------------------- door leaves
    const leaves = [['Door_L', 1], ['Door_R', -1]].map(([n, s]) => {
      const leaf = node(n); if (!leaf) return null;
      return { leaf, s, q0: leaf.getWorldQuaternion(new THREE.Quaternion()) };
    }).filter(Boolean);
    const door = { open: false, t: 0, tw: null };
    const _qa = new THREE.Quaternion(), _qp = new THREE.Quaternion(), Y = V(0, 1, 0);
    function poseDoor(t) {
      door.t = t;
      for (const L_ of leaves) {
        _qa.setFromAxisAngle(Y, L_.s * 100 * DEG * t).multiply(L_.q0);
        L_.leaf.parent.getWorldQuaternion(_qp);
        L_.leaf.quaternion.copy(_qp.invert().multiply(_qa));
        L_.leaf.updateMatrixWorld(true);
      }
      renderer.shadowMap.needsUpdate = true;
    }

    // ---------------------------------------------------------------- navigation
    const nav = new NavGrid({ cell: 0.25, radius: 0.3, maxStep: 0.3 });
    let navOk = true;
    try { nav.build(walkMeshes, lockedMeshes); } catch (e) { navOk = false; console.warn('[world3d] navigation disabled:', e.message); }

    // ---------------------------------------------------------------- characters
    const fig = buildFigure(PALETTES.player);
    fig.root.name = 'Player';
    const anim = new FigureAnim(fig);
    scene.add(fig.root);
    const marks = makeGroundMarks();
    scene.add(marks.blob, marks.ring);
    // ch.gy = exact surface height under the feet (also the layer hint for the next lookup); ch.pos.y eases towards it
    const ch = { pos: V(), gy: 0, path: null, idx: 0, speedNow: 0, pendingKey: null, arrive: null, faceAt: null, faceT: 0, exitFired: false, onArrived: [] };
    // test hooks (debug.walkLog / debug.trace): every planned path, and optionally the feet position per frame
    const dbg = { log: [], trace: null };
    function placeChar(p, yaw) {
      ch.pos.copy(p);
      if (navOk) ch.pos.y = nav.heightAt(p.x, p.z, p.y);
      ch.gy = ch.pos.y;
      ch.path = null; ch.speedNow = 0;
      if (yaw != null) { anim.yaw = anim.targetYaw = yaw; }
      syncChar();
    }
    function syncChar() {
      fig.root.position.copy(ch.pos);
      marks.blob.position.set(ch.pos.x, ch.pos.y + 0.025, ch.pos.z);
      marks.ring.position.set(ch.pos.x, ch.pos.y + 0.03, ch.pos.z);
    }
    const npcs = [];
    {
      const pals = [PALETTES.npc1, PALETTES.npc2, PALETTES.npc3];
      let i = 0;
      root.traverse(n => {
        if (!/^Npc_\d+/.test(n.name)) return;
        const f = buildFigure(pals[i++ % pals.length]);
        const a = new FigureAnim(f);
        f.root.position.copy(n.getWorldPosition(V()));
        const dir = V(0, 0, 1).applyQuaternion(n.getWorldQuaternion(new THREE.Quaternion()));
        a.yaw = a.targetYaw = Math.atan2(dir.x, dir.z);
        f.root.scale.setScalar(0.96 + 0.08 * ((i * 37) % 10) / 10);
        // townsfolk get the half-weight Far ink, so only the player is a fully inked dark figure (fix 12-16, art review 1).
        // Figures are never picked (castAt skips isFigure), so moving them off the INK layer is safe.
        f.root.traverse(m => { if (m.isMesh) { m.userData.isFigure = true; m.layers.set(L.FAR); } });
        scene.add(f.root); npcs.push(a);
      });
    }

    // ---------------------------------------------------------------- camera + post
    const rig = new CameraRig({ fov: 20, target: viewTarget, dist: viewDist });
    rig.bounds = walkBox.clone().expandByScalar(4);
    // 12-16 pm: the free view follows the figure (dead zone in camera.js) around a home at the play-area centre
    rig.followOf = out => out.set(ch.pos.x, ch.pos.y + 0.9, ch.pos.z);
    rig.playPts = playPoints();
    rig.home = playHome(rig.playPts);
    // everything the player walks between and reads (phones fit their width: camera.js playZoom)
    function playPoints() {
      const pts = [startPos, ...Object.values(spots)].filter(Boolean);
      for (const k of KEYS) { const t = targetOf(k); if (t) pts.push(t); }
      if (objBox.door && !objBox.door.isEmpty()) pts.push(objBox.door.getCenter(V()).setY(objBox.door.max.y));
      return pts;
    }
    function playHome(pts) {
      // centre of those points in the default view's screen plane
      const az = rig.def.az, el = rig.def.el, o = rig.def.target;
      const right = V(Math.cos(az), 0, -Math.sin(az)), up = V(-Math.sin(el) * Math.sin(az), Math.cos(el), -Math.sin(el) * Math.cos(az));
      let r0 = Infinity, r1 = -Infinity, u0 = Infinity, u1 = -Infinity;
      for (const p of pts) { const d = V().subVectors(p, o), r = d.dot(right), u = d.dot(up); r0 = Math.min(r0, r); r1 = Math.max(r1, r); u0 = Math.min(u0, u); u1 = Math.max(u1, u); }
      return o.clone().addScaledVector(right, (r0 + r1) / 2).addScaledVector(up, (u0 + u1) / 2);
    }
    // the game opens on the whole tower, holds a moment, then eases down to the play view
    function openingView() {
      if (reduce()) { rig.recentre(true); return; }
      rig.overview(true);
      rig.recentre(false, FLY_DUR, FLY_HOLD);
    }
    const camera = rig.camera;
    const post = new Post(renderer);
    post.setFade(viewDist);

    // ---------------------------------------------------------------- picking
    const pickables = allMeshes.filter(m => m.layers.isEnabled(L.INK) && !walkSet.has(m) && m !== lampPool);
    const raycaster = new THREE.Raycaster(); raycaster.layers.set(L.INK);
    for (const m of pickables) { if (!m.geometry.boundingBox) m.geometry.computeBoundingBox(); if (!m.geometry.boundingSphere) m.geometry.computeBoundingSphere(); }
    const ndcOf = (cx, cy) => { const r = canvas.getBoundingClientRect(); return new THREE.Vector2((cx - r.left) / r.width * 2 - 1, -((cy - r.top) / r.height) * 2 + 1); };
    function castAt(ndc) {
      raycaster.setFromCamera(ndc, camera);
      const hits = raycaster.intersectObjects(pickables, false);
      for (const h of hits) { if (h.object.visible && !h.object.userData.isFigure && !isCut(h.point, h.object)) return h; }
      return null;
    }
    // JS twin of cutAway() in toon.js: scenery cut away by the focus cone cannot be clicked either
    const _q = V(), _d = V(), _u = V();
    function isCut(w, obj) {
      const U = CUT;
      if (U.uCutK.value < 0.001 || w.y < U.uCutFloor.value || (obj && obj.userData.pick && obj.userData.pick === st.focus)) return false;
      _d.subVectors(U.uCutB.value, U.uCutA.value); const L = _d.length(); _d.divideScalar(L);
      const t = _q.subVectors(w, U.uCutA.value).dot(_d);
      if (t <= 0 || t >= L) return false;
      _q.sub(_u.copy(_d).multiplyScalar(t));
      _u.crossVectors(U.uCutRight.value, _d).normalize();
      const sK = t / L * U.uCutK.value;
      const x = _q.dot(U.uCutRight.value) / Math.max(U.uCutRW.value * sK, 1e-3), y = _q.dot(_u) / Math.max(U.uCutRH.value * sK, 1e-3);
      if (x * x + y * y > 1) return false;
      const k = U.uKeep.value, dx = w.x - k.x, dz = w.z - k.z;
      return !(dx * dx + dz * dz < k.w * k.w && w.y < k.y + 1.9);
    }

    rig.pickSurface = ndc => { const h = castAt(ndc); return h ? h.point : null; };

    // ---------------------------------------------------------------- state
    const st = { hover: null, selected: null, focus: null, lamp: false, lampT: 0, labels: Object.assign({}, o.labels) };
    let dirty = true, disposed = false;

    // ---------------------------------------------------------------- render loop
    let raf = 0, last = performance.now(), lastWake = performance.now(), ambientTimer = 0, readyResolve;
    const ready = new Promise(r => { readyResolve = r; });
    let frames = 0;
    function request() { if (!raf && !disposed) raf = requestAnimationFrame(frame); }
    function wake() { lastWake = performance.now(); request(); }
    function scheduleAmbient() {
      if (ambientTimer || disposed) return;
      const idleFor = performance.now() - lastWake;
      if (idleFor > 25000) return;                       // sleep: nothing moves until the next input
      ambientTimer = setTimeout(() => { ambientTimer = 0; ambientFrame = true; request(); }, 100);
    }
    let ambientFrame = false;
    const _p = V();
    function frame(now) {
      raf = 0;
      const dt = clamp((now - last) / 1000, 0, 0.25); last = now;
      const sdt = dt * speed;
      let active = false;
      if (tweens.tick(sdt)) active = true;
      if (rig.update(sdt)) { active = true; dirty = true; }
      if (updateChar(sdt)) active = true;
      if (stoneTex.typing) { stoneTex.update(sdt); active = true; dirty = true; }
      if (updateCut(sdt)) { active = true; dirty = true; }
      if (ambientFrame) {
        ambientFrame = false;
        if (stoneTex.update(sdt)) dirty = true;
        for (const a of npcs) a.update(Math.min(sdt, 0.12), 0);
        dirty = true;
      }
      if (active || dirty) { renderNow(); dirty = false; }
      if (active) request(); else scheduleAmbient();
    }
    // focus cutaway: grows once the camera has arrived, shrinks as soon as the focus is released
    let cutK = 0;
    const _cr = V(), _cd = V();
    function updateCut(dt) {
      const k = st.focus;
      const f = k ? faces[k] || null : null;
      const want = rig.mode === 'focus' && k && !rig.tw ? 1 : 0;
      const next = want ? (reduce() ? 1 : Math.min(1, cutK + dt / 0.35)) : 0;
      const changed = next !== cutK; cutK = next;
      CUT.uCutK.value = cutK;
      if (cutK > 0) {
        CUT.uCutA.value.copy(camera.position);
        if (f) {
          CUT.uCutB.value.copy(f.center).addScaledVector(f.normal, 0.6);
          CUT.uCutRW.value = f.w / 2 + 0.3; CUT.uCutRH.value = f.h / 2 + 0.25;
          _cr.copy(f.right);
          CUT.uCutFloor.value = (spots[k] ? spots[k].y : f.center.y - f.h) + 0.12;
        } else {
          const b = objBox[k]; if (!b || b.isEmpty()) { CUT.uCutK.value = 0; return changed; }
          const c = b.getCenter(V()), r = b.getSize(V()).length() / 2;
          _cd.subVectors(camera.position, c).normalize();
          CUT.uCutB.value.copy(c).addScaledVector(_cd, r + 0.3);
          CUT.uCutRW.value = CUT.uCutRH.value = r * 0.6;
          _cr.set(_cd.z, 0, -_cd.x).normalize();
          CUT.uCutFloor.value = (spots[k] ? spots[k].y : b.min.y) + 0.12;
        }
        _cd.subVectors(CUT.uCutB.value, camera.position).normalize();
        _cr.addScaledVector(_cd, -_cr.dot(_cd)).normalize();
        CUT.uCutRight.value.copy(_cr);
        CUT.uKeep.value.set(ch.pos.x, ch.pos.y, ch.pos.z, 0.55);
      }
      return changed;
    }
    function renderNow() {
      const hl = { sel: st.selected ? pickMeshes[st.selected] || [] : [], hov: st.hover && st.hover !== st.selected ? pickMeshes[st.hover] || [] : [] };
      HAZE.uViewH.value = renderer.domElement.height;
      // the saffron "you are here" ring is sized for the far default view; in close-ups it fades to a hint (fix 12-16)
      marks.ring.material.opacity = 0.75 * (0.4 + 0.6 * THREE.MathUtils.smoothstep(camera.position.distanceTo(ch.pos), 25, 60));
      post.render(scene, camera, hl);
      placeOverlay();
      frames++;
      if (frames === 1) readyResolve();
    }
    function project(p) {
      _p.copy(p).project(camera);
      if (_p.z > 1 || _p.z < -1) return null;
      const w = wrap.clientWidth, h = wrap.clientHeight;
      return { x: (_p.x * 0.5 + 0.5) * w, y: (-_p.y * 0.5 + 0.5) * h };
    }
    // badges sit just above the object (the CSS lifts them clear of the anchor); below=true: under it (tablet hover labels)
    function anchorOf(k, below = false) {
      const b = objBox[k]; if (!b || b.isEmpty()) return null;
      return V((b.min.x + b.max.x) / 2, below ? b.min.y - 0.15 : b.max.y + 0.15, (b.min.z + b.max.z) / 2);
    }
    function placeOverlay() {
      const w = wrap.clientWidth, h = wrap.clientHeight;
      for (let n = 1; n <= 5; n++) {
        const k = 'T' + n, a = anchorOf(k), p = a && project(a);
        // while focused the faces carry their own number, so the floating badges step aside
        overlay.placeBadge(k, !st.focus && p && p.x > -20 && p.y > -20 && p.x < w + 20 && p.y < h + 20 ? p : null);
      }
      // no floating label for the object in close-up: its face is already filling the view
      if (st.hover && !(st.hover === st.focus && rig.mode === 'focus')) {
        // tablets carry their number badge above, so their label goes underneath (no overlap with a neighbour's badge)
        const below = /^T\d$/.test(st.hover), a = anchorOf(st.hover, below), p = a && project(a);
        overlay.showLabel(st.hover, st.labels[st.hover] || st.hover, p ? (below ? { x: p.x, y: p.y, below: true } : { x: p.x, y: p.y - 18 }) : null);
      } else overlay.showLabel(null);
    }

    // ---------------------------------------------------------------- character movement
    function updateChar(dt) {
      let busy = false;
      if (ch.path) {
        busy = true;
        ch.speedNow = damp(ch.speedNow, WALK_SPEED, 9, dt);
        let remain = Math.max(ch.speedNow, 0.6) * dt, dx = 0, dz = 0;
        while (remain > 0 && ch.path) {
          const tgt = ch.path[ch.idx];
          dx = tgt.x - ch.pos.x; dz = tgt.z - ch.pos.z;
          const d = Math.hypot(dx, dz);
          if (d > 1e-4) anim.targetYaw = Math.atan2(dx, dz);
          if (d <= remain) {
            moveFeet(tgt.x, tgt.z); if (tgt.y != null) ch.gy = tgt.y;   // path points sit on nav nodes: re-sync the layer
            remain -= d; ch.idx++;
            if (ch.idx >= ch.path.length) { ch.path = null; arrived(); }
          } else { moveFeet(ch.pos.x + dx / d * remain, ch.pos.z + dz / d * remain); remain = 0; }
        }
      } else ch.speedNow = 0;
      // ease the body towards the surface (smooths cell steps); keep rendering until it has settled
      if (Math.abs(ch.gy - ch.pos.y) > 0.002) { ch.pos.y = damp(ch.pos.y, ch.gy, 18, dt); busy = true; } else ch.pos.y = ch.gy;
      if (dbg.trace && busy) { dbg.trace.push(+ch.pos.x.toFixed(3), +ch.pos.y.toFixed(3), +ch.pos.z.toFixed(3), door.open ? 1 : 0); if (dbg.trace.length > 400000) dbg.trace.splice(0, 40000); }
      if (ch.faceAt) {
        anim.targetYaw = ch.faceAt.yaw;
        ch.faceT += dt;
        if (Math.abs(angleDiff(anim.yaw, anim.targetYaw)) < 0.12 || ch.faceT > 0.5) { const cb = ch.faceAt.cb; ch.faceAt = null; cb && cb(); }
        busy = true;
      }
      const moving = anim.update(dt, ch.path ? ch.speedNow : 0);
      syncChar();
      if (navOk && door.open && exitPos && !exitPromise && !ch.exitFired && ch.pos.distanceTo(exitPos) < 0.9) {
        ch.exitFired = true; o.onExit();
      } else if (ch.exitFired && !exitPromise && exitPos && ch.pos.distanceTo(exitPos) > 2.0) {
        ch.exitFired = false;      // walked away from the portal: walking back in fires onExit again (fix 12-16, QA-10)
      }
      return busy || moving;
    }
    // move the feet horizontally in <= 0.2 m sub-steps so the surface lookup never loses its layer, even after a long frame
    function moveFeet(x, z) {
      if (!navOk) { ch.pos.x = x; ch.pos.z = z; return; }
      const x0 = ch.pos.x, z0 = ch.pos.z, n = Math.max(1, Math.ceil(Math.hypot(x - x0, z - z0) / 0.2));
      for (let k = 1; k <= n; k++) ch.gy = nav.heightAt(x0 + (x - x0) * k / n, z0 + (z - z0) * k / n, ch.gy);
      ch.pos.x = x; ch.pos.z = z;
    }
    function arrived() {
      const cb = ch.arrive; ch.arrive = null;
      cb && cb();
    }
    function faceTowards(p, cb) {
      const yaw = Math.atan2(p.x - ch.pos.x, p.z - ch.pos.z);
      ch.faceAt = { yaw, cb }; ch.faceT = 0; wake();
    }
    function targetOf(k) {
      if (faces[k]) return faces[k].center;
      const b = objBox[k]; return b && !b.isEmpty() ? b.getCenter(V()) : null;
    }
    function stopWalking() { ch.path = null; ch.arrive = null; ch.pendingKey = null; ch.faceAt = null; }
    function goTo(point, arrive) {
      if (!navOk) { placeChar(point); arrive && arrive(); return true; }
      const res = nav.findPath(V(ch.pos.x, ch.gy, ch.pos.z), point);
      if (!res) return false;
      dbg.log.push({ door: door.open, pts: res.points.map(q => [+q.x.toFixed(3), +q.y.toFixed(3), +q.z.toFixed(3)]) });
      if (dbg.log.length > 600) dbg.log.shift();
      ch.path = res.points.length > 1 ? res.points : null; ch.idx = 1; ch.arrive = arrive || null;
      if (!ch.path) arrive && arrive();
      wake();
      return true;
    }
    function walkTo(k) {
      if (!KEYS.includes(k)) return;
      if (exitPromise) return;                      // the exit walk owns the character until it ends (fix 12-16, QA-01)
      stopWalking();
      ch.pendingKey = k;
      const fire = () => { if (ch.pendingKey !== k) return; ch.pendingKey = null; o.onPick(k); };
      const look = () => { const t = targetOf(k); if (t) faceTowards(t, fire); else fire(); };
      const spot = spots[k];
      if (!spot) { look(); return; }
      const flat = Math.hypot(spot.x - ch.pos.x, spot.z - ch.pos.z);
      if (flat < 0.3 && Math.abs(spot.y - ch.gy) < 0.5) { look(); return; }
      if (!goTo(spot, look)) look();                // unreachable: still open the panel
    }

    // ---------------------------------------------------------------- focus framing
    function focusParams(k) {
      const f = faces[k];
      let target, az, el, dist;
      if (k === 'door' && f) {
        // frame leaves + plaque together, but never let the plaque get smaller than ~34% of the free width:
        // if both do not fit, keep the plaque fully in view and show as much of the door as fits.
        const pts = [];
        for (const nm of ['Door_L', 'Door_R', 'Door_Plaque']) {
          const m = node(nm); if (!m) continue;
          m.traverse(c => { if (c.isMesh) { const p = c.geometry.attributes.position; for (let i = 0; i < p.count; i++) pts.push(V().fromBufferAttribute(p, i).applyMatrix4(c.matrixWorld)); } });
        }
        let r0 = -f.w / 2, r1 = f.w / 2, u0 = -f.h / 2, u1 = f.h / 2;
        for (const p of pts) { const d = V().subVectors(p, f.center); r0 = Math.min(r0, d.dot(f.right)); r1 = Math.max(r1, d.dot(f.right)); u0 = Math.min(u0, d.y); u1 = Math.max(u1, d.y); }
        const n = V(f.normal.x, 0, f.normal.z).normalize();
        // fix 12-16 (art review 2): see DOOR_TURN / DOOR_EL / DOOR_PLAQUE_PX at the top
        az = Math.atan2(n.x, n.z) + DOOR_TURN * DEG; el = DOOR_EL * DEG;
        dist = rig.distToFrame((r1 - r0) * 1.12, (u1 - u0) * 1.1, 0.86);
        const fa = rig.freeArea(), minFrac = clamp(DOOR_PLAQUE_PX / Math.max(1, fa.w * Math.cos(DOOR_TURN * DEG)), 0.18, 0.6);
        const dMax = rig.distToFrame(f.w, f.h, minFrac);
        let tr = (r0 + r1) / 2, tu = (u0 + u1) / 2;
        if (dist > dMax) {
          dist = dMax;
          const a = rig.freeArea(), halfH = dist * rig.fovTan * a.h / rig.vh, halfW = halfH * a.w / a.h;
          const mH = halfH * 0.12, mW = halfW * 0.08;
          tu = clamp(tu, f.h / 2 - halfH + mH, halfH - mH - f.h / 2);
          tr = clamp(tr, f.w / 2 - halfW + mW, halfW - mW - f.w / 2);
        }
        target = f.center.clone().addScaledVector(f.right, tr); target.y += tu;
      } else if (f) {
        const n = V(f.normal.x, 0, f.normal.z).normalize();
        az = Math.atan2(n.x, n.z);
        // look over the character's head when it stands at the spot
        const sp = spots[k];
        let need = 12 * DEG;
        if (sp) {
          const dSpot = Math.max(0.6, V().subVectors(f.center, sp).dot(n));
          need = Math.atan2(sp.y + CHAR_H + 0.12 - f.bottom, dSpot);
        }
        el = clamp(need, 12 * DEG, 32 * DEG);
        target = f.center.clone();
        // narrow free areas (phones) get a fuller frame so the slate/tablet text stays legible
        const fw = rig.freeArea().w, fill = fw < 560 ? 0.8 : fw < 760 ? 0.7 : 0.62;
        dist = rig.distToFrame(f.w * 1.12, f.h * 1.25, fill);
      } else {
        const b = objBox[k]; if (!b || b.isEmpty()) return null;
        target = b.getCenter(V()); const size = b.getSize(V());
        az = rig.def.az; el = 26 * DEG;
        dist = rig.distToFrame(Math.max(size.x, size.z) * 2.6, size.y * 1.6, 0.6);
      }
      dist = clamp(dist, 4, viewDist * 0.6);
      // keep a clear line of sight from the object to the camera (try a few variations)
      const tries = [[0, 0], [0, 8], [12, 0], [-12, 0], [0, 16], [20, 6], [-20, 6]];
      for (const [daz, del] of tries) {
        const a = az + daz * DEG, e = Math.min(44 * DEG, el + del * DEG);
        const camPos = V(target.x + dist * Math.cos(e) * Math.sin(a), target.y + dist * Math.sin(e), target.z + dist * Math.cos(e) * Math.cos(a));
        if (clearLine(target, camPos, k)) { az = a; el = e; break; }
      }
      return { key: k, target, az, el, dist };
    }
    function clearLine(from, to, k) {
      const dir = V().subVectors(to, from), len = dir.length(); dir.normalize();
      const rc = new THREE.Raycaster(from.clone().addScaledVector(dir, 0.3), dir, 0, len); rc.layers.set(L.INK);
      const hits = rc.intersectObjects(pickables, false);
      return !hits.some(h => h.object.visible && !h.object.userData.isFigure && h.object.userData.pick !== k);
    }

    // ---------------------------------------------------------------- input
    const pointers = new Map();
    let drag = null, pinch = null, hoverPending = null, hoverTimer = 0;
    const isTouch = e => e.pointerType === 'touch';
    function onDown(e) {
      if (e.button !== undefined && e.button > 0 && e.pointerType === 'mouse') return;
      try { canvas.setPointerCapture(e.pointerId); } catch (_) { /* ignore */ }
      pointers.set(e.pointerId, { x: e.clientX, y: e.clientY });
      if (pointers.size === 1) drag = { id: e.pointerId, x0: e.clientX, y0: e.clientY, x: e.clientX, y: e.clientY, moved: false, touch: isTouch(e) };
      else if (pointers.size === 2) {
        const [a, b] = [...pointers.values()];
        pinch = { d: Math.hypot(a.x - b.x, a.y - b.y) };
        if (drag) drag.moved = true;
      }
      wake();
    }
    function onMove(e) {
      if (pointers.has(e.pointerId)) {
        const p = pointers.get(e.pointerId); p.x = e.clientX; p.y = e.clientY;
        if (pointers.size >= 2 && pinch) {
          const [a, b] = [...pointers.values()], d = Math.hypot(a.x - b.x, a.y - b.y);
          if (pinch.d > 0) rig.zoomBy(d / pinch.d, ndcOf((a.x + b.x) / 2, (a.y + b.y) / 2));
          pinch.d = d; wake(); return;
        }
        if (drag && drag.id === e.pointerId) {
          const dx = e.clientX - drag.x, dy = e.clientY - drag.y;
          drag.x = e.clientX; drag.y = e.clientY;
          if (!drag.moved && Math.hypot(e.clientX - drag.x0, e.clientY - drag.y0) > (drag.touch ? 10 : 5)) drag.moved = true;
          if (drag.moved) {
            rig.rotate(-dx * 0.26 * DEG, dy * 0.2 * DEG);
            canvas.style.cursor = 'grabbing'; setHover(null); wake();
          }
        }
        return;
      }
      if (e.pointerType === 'mouse') { hoverPending = { x: e.clientX, y: e.clientY }; scheduleHover(); }
    }
    function onUp(e) {
      const wasDrag = drag && drag.id === e.pointerId ? drag : null;
      pointers.delete(e.pointerId);
      try { canvas.releasePointerCapture(e.pointerId); } catch (_) { /* ignore */ }
      if (pointers.size < 2) pinch = null;
      if (wasDrag) {
        drag = null;
        canvas.style.cursor = st.hover ? 'pointer' : '';
        if (!wasDrag.moved && e.type === 'pointerup') click(e.clientX, e.clientY);
      }
    }
    function onLeave(e) { if (e.pointerType === 'mouse' && !pointers.size) { hoverPending = null; setHover(null); } }
    function onWheel(e) {
      e.preventDefault();
      const dy = e.deltaMode === 1 ? e.deltaY * 16 : e.deltaY;
      rig.zoomBy(Math.exp(-clamp(dy, -240, 240) * 0.0016), ndcOf(e.clientX, e.clientY)); wake();
    }
    function scheduleHover() {
      if (hoverTimer) return;
      hoverTimer = setTimeout(() => {
        hoverTimer = 0;
        if (!hoverPending || pointers.size) return;
        const h = castAt(ndcOf(hoverPending.x, hoverPending.y));
        setHover(h && h.object.userData.pick ? h.object.userData.pick : null);
      }, 50);
    }
    function setHover(k) {
      if (st.hover === k) return;
      st.hover = k; canvas.style.cursor = k ? 'pointer' : '';
      dirty = true; wake();
    }
    function click(cx, cy) {
      wake();
      if (exitPromise) return;                      // no steering during the exit walk (fix 12-16, QA-01); drag and zoom still work
      const h = castAt(ndcOf(cx, cy));
      if (h && h.object.userData.pick) { walkTo(h.object.userData.pick); return; }
      if (h && navOk) {
        const n = nav.nearest(h.point, 2.5);
        if (n >= 0) { stopWalking(); goTo(nav.nodePos(n)); }
      }
      o.onGround();
    }
    canvas.addEventListener('pointerdown', onDown);
    canvas.addEventListener('pointermove', onMove);
    canvas.addEventListener('pointerup', onUp);
    canvas.addEventListener('pointercancel', onUp);
    canvas.addEventListener('pointerleave', onLeave);
    canvas.addEventListener('wheel', onWheel, { passive: false });
    canvas.addEventListener('contextmenu', e => e.preventDefault());

    // ---------------------------------------------------------------- resize
    let lastSize = '';
    function resize() {
      const w = wrap.clientWidth, h = wrap.clientHeight;
      if (!w || !h) return;
      // fix 12-16 (art review 3): DPR-1 screens render at 1.5x and the browser scales the canvas down, which
      // anti-aliases the 1-px ink; still capped at 2x and 5.2 MP
      const dpr = Math.min(2, Math.max(window.devicePixelRatio || 1, MIN_DPR), Math.sqrt(5.2e6 / (w * h)));
      const key = w + 'x' + h + '@' + dpr.toFixed(3);
      if (key === lastSize) return;
      lastSize = key;
      renderer.setPixelRatio(dpr); renderer.setSize(w, h, false);
      const bw = renderer.domElement.width, bh = renderer.domElement.height;
      post.setSize(bw, bh, dpr);
      rig.setViewport(w, h);
      overlay.el.classList.toggle('small', w < 560);                // phones: smaller number badges
      stoneTex.setLarge(w < 560 || h > w * 1.25);                  // phones: bigger slate text, fewer lines (QA-11)
      post.setFade(rig.baseDist);                                  // ink weight follows the (portrait-widened) default view
      if (rig.mode === 'focus' && rig.focusKey) refocus();
      dirty = true; request();
    }
    const ro = new ResizeObserver(() => resize()); ro.observe(wrap);
    function refocus() {
      const fz = focusParams(rig.focusKey); if (!fz) return;
      const f = rig.fz; if (!f) return;
      f.target = fz.target; f.dist = fz.dist;
      rig.retarget();
    }

    // ---------------------------------------------------------------- effects
    let lampTw = null;
    function poseLamp(t) {
      st.lampT = t;
      for (const m of lampGlass) m.emissiveIntensity = 1.35 * t;
      lampLight.intensity = 3.5 * t;
      if (lampPool) { lampPool.material.opacity = t; lampPool.visible = t > 0.001; }
      if (lampHalo) { lampHalo.material.opacity = 0.75 * t; lampHalo.visible = t > 0.001; }
      dirty = true;
    }
    function setLamp(on, { instant } = {}) {
      on = !!on; st.lamp = on;
      tweens.kill(lampTw);
      const from = st.lampT, to = on ? 1 : 0;
      if (instant || reduce()) { poseLamp(to); wake(); return; }
      lampTw = tweens.add(0.6, k => poseLamp(from + (to - from) * k), null, t => t);
      wake();
    }
    let doorTw = null;
    function setDoor(open, { instant } = {}) {
      open = !!open; door.open = open;
      if (navOk) nav.setOpen(open);
      if (!open) ch.exitFired = false;
      tweens.kill(doorTw);
      const from = door.t, to = open ? 1 : 0;
      if (instant || reduce()) { poseDoor(to); dirty = true; wake(); return; }
      doorTw = tweens.add(1.6 * Math.abs(to - from) || 0.01, k => { poseDoor(from + (to - from) * k); dirty = true; }, null, easeInOutCubic);
      wake();
    }

    let exitPromise = null, exitResolve = null;
    function playExit() {
      if (exitPromise) return exitPromise;
      exitPromise = new Promise(resolve => {
        exitResolve = resolve;
        const finish = () => {
          if (exitResolve !== resolve) return;
          const fire = !ch.exitFired; ch.exitFired = true;
          exitPromise = null; exitResolve = null; resolve(); if (fire) o.onExit();
        };
        if (!door.open) setDoor(true, { instant: true });
        stopWalking();
        const lift = landing2 || (exitPos ? exitPos.clone().add(V(0, 20, 0)) : rig.def.target.clone());
        if (reduce() || !exitPos) {
          if (exitPos) placeChar(exitPos);
          rig.riseTo(lift, 0); dirty = true; wake(); finish(); return;
        }
        let walked = false, rose = false;
        const done = () => { if (walked && rose) finish(); };
        if (!goTo(exitPos, () => { walked = true; done(); })) { placeChar(exitPos); walked = true; }
        tweens.add(0.7, () => {}, () => rig.riseTo(lift, 2.8, () => { rose = true; done(); }), t => t);
        wake();
      });
      return exitPromise;
    }

    function reset() {
      tweens.clear(); lampTw = doorTw = null;
      stopWalking();
      setLamp(false, { instant: true });
      setDoor(false, { instant: true });
      ch.exitFired = false; exitPromise = null;
      if (exitResolve) { const r = exitResolve; exitResolve = null; r(); }
      st.selected = null; st.hover = null;
      placeChar(startPos, rig.def.az);
      openingView();
      dirty = true; wake();
    }

    // ---------------------------------------------------------------- start
    placeChar(o.startAt === 'door' && spots.door ? spots.door : startPos, rig.def.az);
    if (o.startAt === 'door' && faces.door) anim.yaw = anim.targetYaw = Math.atan2(faces.door.center.x - ch.pos.x, faces.door.center.z - ch.pos.z);
    resize();                                      // first: the play view is framed for this viewport
    openingView();
    renderer.shadowMap.needsUpdate = true;
    camera.layers.enableAll();
    try { await renderer.compileAsync(scene, camera); } catch (_) { /* older drivers: compile on first frame */ }
    camera.layers.set(0);
    request();

    // ---------------------------------------------------------------- API
    const world = {
      setLabels(map) { Object.assign(st.labels, map || {}); dirty = true; request(); },
      setTablet(n, { code, read } = {}) {
        const k = 'T' + n; const t = tabs[k]; if (!t) return;
        t.set({ code, read }); overlay.setRead(k, !!t.read); dirty = true; request();
      },
      setStone(lines, { instant } = {}) { stoneTex.set(lines, instant || reduce()); dirty = true; wake(); },
      setPlaque({ value, ok } = {}) { plaqueTex.set({ value, ok }); dirty = true; request(); },
      setLamp, setDoor,
      select(k) { const v = k && KEYS.includes(k) ? k : null; if (v === st.selected) return; st.selected = v; dirty = true; request(); },
      focus(k, { instant } = {}) {
        // same key again: no-op, unless the player has turned/zoomed the close-up (then it re-frames, as for ⌖)
        if (k && k === st.focus && rig.mode === 'focus' && rig.fz && !rig.fz.touched && !instant) return;
        if (k && KEYS.includes(k)) {
          const fz = focusParams(k);
          if (fz) { st.focus = k; rig.focusOn(fz, instant || reduce()); }
        } else { st.focus = null; if (rig.mode === 'focus') rig.unfocus(instant || reduce()); }
        wake();
      },
      setInset({ right = 0, bottom = 0 } = {}) {
        rig.setInset(right, bottom);
        if (rig.mode === 'focus' && rig.focusKey) refocus();
        wake();
      },
      recentre() { if (exitPromise) return; st.focus = null; rig.recentre(reduce()); wake(); },   // fix 12-16, QA-02
      walkTo,
      playExit,
      reset,
      resize() { lastSize = ''; resize(); },
      dispose() {
        disposed = true;
        if (raf) cancelAnimationFrame(raf); if (ambientTimer) clearTimeout(ambientTimer); if (hoverTimer) clearTimeout(hoverTimer);
        ro.disconnect();
        if (document.fonts) document.fonts.removeEventListener('loadingdone', redrawFaces);
        canvas.removeEventListener('pointerdown', onDown); canvas.removeEventListener('pointermove', onMove);
        canvas.removeEventListener('pointerup', onUp); canvas.removeEventListener('pointercancel', onUp);
        canvas.removeEventListener('pointerleave', onLeave); canvas.removeEventListener('wheel', onWheel);
        scene.traverse(n => {
          if (n.geometry) n.geometry.dispose();
          if (n.material) for (const m of [].concat(n.material)) { if (m.map) m.map.dispose(); m.dispose(); }
        });
        for (const f of faceTex) f.dispose();
        if (scene.background && scene.background.dispose) scene.background.dispose();
        post.dispose(); renderer.dispose();
        overlay.dispose(); wrap.remove(); releaseCSS();
      },
      debug: null,
    };
    world.debug = {
      ready,
      // a client point where a click really picks `k` (checked by raycast), or for 'ground' a plain walkable point
      // objects: null while the camera is still easing, so a harness polling for a stable point waits for the move
      screenOf(k) {
        if (k !== 'ground' && rig.isMoving()) return null;
        const r = canvas.getBoundingClientRect(), W = wrap.clientWidth, H = wrap.clientHeight;
        const toClient = s => ({ x: r.left + s.x, y: r.top + s.y });
        const ndcS = s => new THREE.Vector2(s.x / W * 2 - 1, -(s.y / H) * 2 + 1);
        // inside the part of the view not covered by the panel (setInset)
        const onScreen = s => s && s.x > 8 && s.y > 8 && s.x < W - rig.inset.right - 8 && s.y < H - rig.inset.bottom - 8;
        if (k === 'ground') {
          if (!navOk) return null;
          const plain = s => { const h = castAt(ndcS(s)); return h && !h.object.userData.pick && nav.nearest(h.point, 0.4) >= 0; };
          for (const rad of [2.5, 3.5, 1.8, 5]) for (let i = 0; i < 16; i++) {
            const a = i / 16 * Math.PI * 2, x = ch.pos.x + Math.cos(a) * rad, z = ch.pos.z + Math.sin(a) * rad;
            if (nav.nodeAt(x, z, ch.gy, 0.35, true) < 0) continue;
            const s = project(V(x, nav.heightAt(x, z, ch.gy), z));
            if (onScreen(s) && plain(s)) return toClient(s);
          }
          // close-ups: scan the free area for any visible walkable floor
          for (let j = 7; j >= 1; j--) for (let i = 1; i <= 9; i++) {
            const s = { x: (W - rig.inset.right) * i / 10, y: (H - rig.inset.bottom) * j / 8 };
            if (plain(s)) return toClient(s);
          }
          return null;
        }
        if (!KEYS.includes(k)) { const n = byName[k]; const s = n && project(n.getWorldPosition(V())); return s ? toClient(s) : null; }
        const cand = [];
        if (faces[k]) cand.push(faces[k].center.clone());
        if (k === 'lamp') { const g = node('Lamp_Glass'); if (g) cand.push(new THREE.Box3().setFromObject(g).getCenter(V())); }
        const b = objBox[k];
        if (b && !b.isEmpty()) for (const f of [0.4, 0.7, 0.2, 0.9]) { const c = b.getCenter(V()); c.y = b.min.y + (b.max.y - b.min.y) * f; cand.push(c); }
        for (const m of pickMeshes[k] || []) cand.push(new THREE.Box3().setFromObject(m).getCenter(V()));
        let first = null;
        for (const p of cand) {
          const s = project(p); if (!onScreen(s)) continue;
          first = first || s;
          const h = castAt(ndcS(s));
          if (h && h.object.userData.pick === k) return toClient(s);
        }
        return first ? toClient(first) : null;
      },
      worldToScreen(x, y, z) { const s = project(V(x, y, z)); if (!s) return null; const r = canvas.getBoundingClientRect(); return { x: r.left + s.x, y: r.top + s.y }; },
      charScreen() { const s = project(V(ch.pos.x, ch.pos.y + 0.8, ch.pos.z)); if (!s) return null; const r = canvas.getBoundingClientRect(); return { x: r.left + s.x, y: r.top + s.y }; },
      state() {
        return {
          pos: { x: ch.pos.x, y: ch.pos.y, z: ch.pos.z }, walking: !!ch.path, pending: ch.pendingKey, yaw: anim.yaw,
          cam: rig.state(), door: door.open, doorT: door.t, lamp: st.lamp, lampT: st.lampT,
          focus: st.focus, selected: st.selected, sel: st.selected, hover: st.hover, frames, exitFired: ch.exitFired, navOk,
        };
      },
      teleport(k) {
        let p = null;
        if (spots[k]) p = spots[k]; else if (k === 'start') p = startPos; else if (k === 'exit') p = exitPos; else if (byName[k]) p = byName[k].getWorldPosition(V());
        if (!p) return false;
        stopWalking(); placeChar(p); dirty = true; wake(); return true;
      },
      setSpeed(m) { speed = Math.max(0.05, Number(m) || 1); },
      zone(z) { if (z) { Object.assign(rig.dz, z); rig.moved = true; wake(); } return { ...rig.dz }; },   // follow dead zone (camera.js DZ)
      // test hooks: walkLog() -> [{door, pts:[[x,y,z]...]}] (one entry per planned path; take = also clear);
      // trace(true) starts recording the feet per frame while the character moves, trace() returns and clears
      // the flat list [x, y, z, doorOpen, ...], trace(false) stops. three.js world coordinates.
      walkLog(take = true) { const out = dbg.log.slice(); if (take) dbg.log.length = 0; return out; },
      trace(on) {
        if (on === true) { if (!dbg.trace) dbg.trace = []; return []; }
        const out = dbg.trace ? dbg.trace.slice() : [];
        if (on === false) dbg.trace = null; else if (dbg.trace) dbg.trace.length = 0;
        return out;
      },
      walkTris() {   // the Walk / WalkLocked triangles in world coordinates, flat [x,y,z]*3 per triangle
        const grab = ms => { const a = []; const p = V(); for (const m of ms) { m.updateWorldMatrix(true, false); const g = m.geometry, pos = g.attributes.position, idx = g.index, n = idx ? idx.count : pos.count; for (let i = 0; i < n; i++) { p.fromBufferAttribute(pos, idx ? idx.getX(i) : i).applyMatrix4(m.matrixWorld); a.push(+p.x.toFixed(4), +p.y.toFixed(4), +p.z.toFixed(4)); } } return a; };
        return { walk: grab(walkMeshes), locked: grab(lockedMeshes) };
      },
      // extras for tests and tuning
      nav: () => (navOk ? nav.stats() : null),
      path(a, b) { const r = navOk && nav.findPath(V(a.x, a.y, a.z), V(b.x, b.y, b.z)); return r ? r.points.map(p => ({ x: p.x, y: p.y, z: p.z })) : null; },
      walkable(x, y, z) { return navOk ? nav.nodeAt(x, z, y, 0.6, true) >= 0 : false; },
      walkToPoint(x, y, z) { stopWalking(); return goTo(V(x, y, z)); },
      worldPos(name) { const n = byName[name]; if (!n) return null; const p = n.getWorldPosition(V()); return { x: p.x, y: p.y, z: p.z }; },
      boxOf(name) { const n = byName[name]; if (!n) return null; const b = new THREE.Box3().setFromObject(n); return { min: b.min.toArray(), max: b.max.toArray() }; },
      face(k) { const f = faces[k]; return f ? { center: f.center.toArray(), normal: f.normal.toArray(), w: f.w, h: f.h } : null; },
      faceScreenRect(k) {
        const f = faces[k]; if (!f) return null;
        const r = canvas.getBoundingClientRect(), pts = [];
        for (const [a, b] of [[-1, -1], [1, -1], [1, 1], [-1, 1]]) {
          const s = project(f.center.clone().addScaledVector(f.right, a * f.w / 2).addScaledVector(f.up, b * f.h / 2));
          if (!s) return null; pts.push({ x: r.left + s.x, y: r.top + s.y });
        }
        const xs = pts.map(p => p.x), ys = pts.map(p => p.y);
        return { x0: Math.min(...xs), x1: Math.max(...xs), y0: Math.min(...ys), y1: Math.max(...ys) };
      },
      setCam({ az, el, zoom } = {}) {
        if (az != null) rig.free.az = rig.def.az + az * DEG; if (el != null) rig.free.el = el * DEG; if (zoom != null) rig.free.zoom = zoom;
        rig.mode = 'free'; rig.clampFree(); rig.tw = null; rig.retarget(); wake();
      },
      zoomAt(factor, cx, cy) { rig.zoomBy(factor, ndcOf(cx, cy)); wake(); },
      settle() { return new Promise(res => { const chk = () => { if (!raf && !ch.path && !rig.tw && !tweens.busy && !stoneTex.typing && !ch.faceAt) res(); else setTimeout(chk, 50); }; chk(); }); },
      renderer, scene, camera, rig, navGrid: nav,
    };
    return world;
  }
}
