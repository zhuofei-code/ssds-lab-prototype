#!/usr/bin/env node
// Checks build/floor1.glb against CONTRACT.md.
//   node scene/check_glb.cjs [path/to/floor1.glb] [--quiet]
// Exit code 0 = all hard checks pass. Positions are reported in Blender coordinates (x, y, z) = glTF (x, -z, y).
'use strict';
const fs = require('fs');
const path = require('path');

const FILE = process.argv.slice(2).find(a => !a.startsWith('--')) || path.join(__dirname, '..', 'build', 'floor1.glb');
const QUIET = process.argv.includes('--quiet');

let fails = 0, warns = 0;
const ok = (cond, msg, detail) => {
  if (cond) { if (!QUIET) console.log('  ok   ' + msg + (detail ? '  ' + detail : '')); }
  else { fails++; console.log('  FAIL ' + msg + (detail ? '  ' + detail : '')); }
  return cond;
};
const warn = (cond, msg, detail) => { if (!cond) { warns++; console.log('  warn ' + msg + (detail ? '  ' + detail : '')); } else if (!QUIET) console.log('  ok   ' + msg + (detail ? '  ' + detail : '')); return cond; };
const f2 = v => v.toFixed(2), f3 = v => v.toFixed(3);
const B = p => `(${f2(p[0])}, ${f2(-p[2])}, ${f2(p[1])})`;        // glTF -> Blender for messages

// ---------------------------------------------------------------- parse GLB
const buf = fs.readFileSync(FILE);
const size = buf.length;
if (buf.readUInt32LE(0) !== 0x46546C67) { console.log('FAIL not a GLB'); process.exit(1); }
const jsonLen = buf.readUInt32LE(12);
if (buf.readUInt32LE(16) !== 0x4E4F534A) { console.log('FAIL first chunk is not JSON'); process.exit(1); }
const gl = JSON.parse(buf.slice(20, 20 + jsonLen).toString('utf8'));
let bin = null;
if (20 + jsonLen < size) {
  const binLen = buf.readUInt32LE(20 + jsonLen);
  bin = buf.slice(28 + jsonLen, 28 + jsonLen + binLen);
}
console.log(`${path.basename(FILE)}: ${(size / 1048576).toFixed(2)} MB, ${gl.nodes.length} nodes, ${(gl.meshes || []).length} meshes, ${(gl.materials || []).length} materials`);

const COMP = { 5120: [1, 'getInt8'], 5121: [1, 'getUint8'], 5122: [2, 'getInt16'], 5123: [2, 'getUint16'], 5125: [4, 'getUint32'], 5126: [4, 'getFloat32'] };
const NCOMP = { SCALAR: 1, VEC2: 2, VEC3: 3, VEC4: 4, MAT4: 16 };
function readAccessor(i) {
  const a = gl.accessors[i], bv = gl.bufferViews[a.bufferView];
  const [cs, fn] = COMP[a.componentType], nc = NCOMP[a.type];
  const stride = bv.byteStride || cs * nc;
  const dv = new DataView(bin.buffer, bin.byteOffset + (bv.byteOffset || 0) + (a.byteOffset || 0));
  const out = [];
  for (let k = 0; k < a.count; k++) {
    const e = [];
    for (let c = 0; c < nc; c++) e.push(dv[fn](k * stride + c * cs, true));
    out.push(nc === 1 ? e[0] : e);
  }
  return out;
}

// ---------------------------------------------------------------- math
const mat = () => [1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1, 0, 0, 0, 0, 1];       // column-major 4x4
function mul(a, b) {
  const o = new Array(16).fill(0);
  for (let c = 0; c < 4; c++) for (let r = 0; r < 4; r++) {
    let s = 0; for (let k = 0; k < 4; k++) s += a[k * 4 + r] * b[c * 4 + k]; o[c * 4 + r] = s;
  }
  return o;
}
function trs(n) {
  if (n.matrix) return n.matrix.slice();
  const [tx, ty, tz] = n.translation || [0, 0, 0], [x, y, z, w] = n.rotation || [0, 0, 0, 1], [sx, sy, sz] = n.scale || [1, 1, 1];
  return [
    (1 - 2 * (y * y + z * z)) * sx, (2 * (x * y + z * w)) * sx, (2 * (x * z - y * w)) * sx, 0,
    (2 * (x * y - z * w)) * sy, (1 - 2 * (x * x + z * z)) * sy, (2 * (y * z + x * w)) * sy, 0,
    (2 * (x * z + y * w)) * sz, (2 * (y * z - x * w)) * sz, (1 - 2 * (x * x + y * y)) * sz, 0,
    tx, ty, tz, 1];
}
const xf = (m, p) => [m[0] * p[0] + m[4] * p[1] + m[8] * p[2] + m[12], m[1] * p[0] + m[5] * p[1] + m[9] * p[2] + m[13], m[2] * p[0] + m[6] * p[1] + m[10] * p[2] + m[14]];
const sub = (a, b) => [a[0] - b[0], a[1] - b[1], a[2] - b[2]];
const add = (a, b) => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const scl = (a, s) => [a[0] * s, a[1] * s, a[2] * s];
const dot = (a, b) => a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
const cross = (a, b) => [a[1] * b[2] - a[2] * b[1], a[2] * b[0] - a[0] * b[2], a[0] * b[1] - a[1] * b[0]];
const len = a => Math.sqrt(dot(a, a));
const nrm = a => scl(a, 1 / len(a));
const deg = r => r * 180 / Math.PI;

// ---------------------------------------------------------------- scene graph
const world = new Array(gl.nodes.length), parentOf = new Array(gl.nodes.length).fill(-1);
gl.nodes.forEach((n, i) => (n.children || []).forEach(c => { parentOf[c] = i; }));
function worldOf(i) {
  if (world[i]) return world[i];
  const l = trs(gl.nodes[i]);
  world[i] = parentOf[i] < 0 ? l : mul(worldOf(parentOf[i]), l);
  return world[i];
}
gl.nodes.forEach((_, i) => worldOf(i));
const byName = {};
gl.nodes.forEach((n, i) => { (byName[n.name] = byName[n.name] || []).push(i); });
const node = name => (byName[name] || [])[0];
const posOf = name => xf(world[node(name)], [0, 0, 0]);
function ancestors(i) { const a = []; for (let p = parentOf[i]; p >= 0; p = parentOf[p]) a.push(p); return a; }

// world-space triangles per node (cached)
const triCache = {};
function trianglesOf(i) {
  if (triCache[i]) return triCache[i];
  const n = gl.nodes[i], tris = [];
  if (n.mesh !== undefined) for (const pr of gl.meshes[n.mesh].primitives) {
    if ((pr.mode ?? 4) !== 4) continue;
    const P = readAccessor(pr.attributes.POSITION).map(p => xf(world[i], p));
    const I = pr.indices !== undefined ? readAccessor(pr.indices) : P.map((_, k) => k);
    for (let k = 0; k < I.length; k += 3) tris.push([P[I[k]], P[I[k + 1]], P[I[k + 2]], pr.material]);
  }
  return (triCache[i] = tris);
}
function localVerts(i) {
  const out = [];
  for (const pr of gl.meshes[gl.nodes[i].mesh].primitives) out.push(...readAccessor(pr.attributes.POSITION));
  return out;
}
const matName = k => (k === undefined ? '(none)' : gl.materials[k].name);

// ---------------------------------------------------------------- 1. required names, exactly once
console.log('\n[names]');
const REQ = ['T1', 'T2', 'T3', 'T4', 'T5', 'T1_Face', 'T2_Face', 'T3_Face', 'T4_Face', 'T5_Face', 'Stone', 'Stone_Face',
  'Door', 'Door_L', 'Door_R', 'Door_Plaque', 'Lamp', 'Lamp_Glass', 'Lamp_Light', 'Lamp_Pool',
  'Spot_T1', 'Spot_T2', 'Spot_T3', 'Spot_T4', 'Spot_T5', 'Spot_Stone', 'Spot_Door', 'Spot_Lamp',
  'Start', 'Exit', 'Walk', 'WalkLocked', 'Sun_Dir', 'View_Default'];
const missing = REQ.filter(n => !byName[n]), dup = REQ.filter(n => byName[n] && byName[n].length > 1);
ok(!missing.length, 'all required nodes present', missing.length ? 'missing: ' + missing.join(', ') : `${REQ.length} names`);
ok(!dup.length, 'each required name exactly once', dup.join(', '));
const suffixed = gl.nodes.map(n => n.name).filter(n => /\.\d{3}$/.test(n));
ok(!suffixed.length, 'no Blender .001 suffixes', suffixed.slice(0, 5).join(', '));
for (const opt of ['Far', 'Upper', 'Landing2', 'Npc_1']) warn(!!byName[opt], 'optional node ' + opt);
if (missing.length) { console.log(`\n${fails} FAIL`); process.exit(1); }
const meshReq = ['T1_Face', 'T2_Face', 'T3_Face', 'T4_Face', 'T5_Face', 'Stone_Face', 'Door_Plaque', 'Door_L', 'Door_R', 'Lamp_Glass', 'Lamp_Pool', 'Walk', 'WalkLocked'];
ok(meshReq.every(n => gl.nodes[node(n)].mesh !== undefined), 'mesh nodes carry meshes');
const emptyReq = ['T1', 'T2', 'T3', 'T4', 'T5', 'Stone', 'Door', 'Lamp', 'Lamp_Light', 'Sun_Dir', 'View_Default', 'Start', 'Exit'];
ok(emptyReq.every(n => gl.nodes[node(n)].mesh === undefined), 'parent/marker nodes are empties');
for (const k of [1, 2, 3, 4, 5]) ok(ancestors(node(`T${k}_Face`)).includes(node(`T${k}`)), `T${k}_Face is under T${k}`);
ok(ancestors(node('Stone_Face')).includes(node('Stone')), 'Stone_Face is under Stone');
for (const n of ['Door_L', 'Door_R', 'Door_Plaque']) ok(ancestors(node(n)).includes(node('Door')), n + ' is under Door');
for (const n of ['Lamp_Glass', 'Lamp_Light', 'Lamp_Pool']) ok(ancestors(node(n)).includes(node('Lamp')), n + ' is under Lamp');

// ---------------------------------------------------------------- default camera (shared by several checks)
const vd = gl.nodes[node('View_Default')];
const DIST = vd.extras && vd.extras.dist;
const EL = 32 * Math.PI / 180, AZ = 225 * Math.PI / 180;            // camera in the -X,-Y Blender quadrant
const toCamB = [Math.cos(AZ) * Math.cos(EL), Math.sin(AZ) * Math.cos(EL), Math.sin(EL)];
const toCam = [toCamB[0], toCamB[2], -toCamB[1]];                     // glTF
const camRight = nrm(cross(toCam.map(v => -v), [0, 1, 0]));         // screen right in glTF
const viewT = posOf('View_Default');
const camPos = add(viewT, scl(toCam, DIST || 112));

// occluders: every mesh except the invisible ones
const HIDDEN = new Set(['Walk', 'WalkLocked', 'Lamp_Pool']);
const occ = [];
gl.nodes.forEach((n, i) => { if (n.mesh !== undefined && !HIDDEN.has(n.name)) for (const t of trianglesOf(i)) occ.push([t[0], t[1], t[2], i]); });
function rayHit(o, d, maxT, skip) {             // Moller-Trumbore; returns nearest node index or -1
  let best = maxT, who = -1;
  for (const [a, b, c, i] of occ) {
    if (skip && skip.has(i)) continue;
    const e1 = sub(b, a), e2 = sub(c, a), p = cross(d, e2), det = dot(e1, p);
    if (Math.abs(det) < 1e-12) continue;
    const inv = 1 / det, s = sub(o, a), u = dot(s, p) * inv;
    if (u < 0 || u > 1) continue;
    const q = cross(s, e1), v = dot(d, q) * inv;
    if (v < 0 || u + v > 1) continue;
    const t = dot(e2, q) * inv;
    if (t > 1e-4 && t < best) { best = t; who = i; }
  }
  return who;
}

// ---------------------------------------------------------------- 2. writing faces
console.log('\n[faces]');
function checkFace(name, W, H) {
  const i = node(name), n = gl.nodes[i], prims = gl.meshes[n.mesh].primitives;
  ok(prims.length === 1 && matName(prims[0].material) === 'Face', `${name} material "Face"`, matName(prims[0].material));
  const tris = trianglesOf(i);
  ok(tris.length === 2, `${name} is one quad`, `${tris.length} triangles`);
  const P = readAccessor(prims[0].attributes.POSITION).map(p => xf(world[i], p));
  const UV = prims[0].attributes.TEXCOORD_0 !== undefined ? readAccessor(prims[0].attributes.TEXCOORD_0) : null;
  ok(P.length === 4, `${name} has 4 vertices`, `${P.length}`);
  const nn = nrm(cross(sub(tris[0][1], tris[0][0]), sub(tris[0][2], tris[0][0])));
  const ctr = scl(P.reduce(add, [0, 0, 0]), 1 / P.length);
  const right = nrm(cross([0, 1, 0], nn));          // seen from the front
  const xs = P.map(p => dot(sub(p, ctr), right)), ys = P.map(p => p[1] - ctr[1]);
  const w = Math.max(...xs) - Math.min(...xs), h = Math.max(...ys) - Math.min(...ys);
  ok(Math.abs(w - W) < 0.002 && Math.abs(h - H) < 0.002, `${name} size ${W} x ${H}`, `${f3(w)} x ${f3(h)}`);
  ok(Math.abs(nn[1]) < 1e-3, `${name} is vertical`);
  // UVs: u 0->1 left->right; v 0->1 bottom->top in Blender = glTF v' = 1 - v (top row v' = 0)
  if (ok(!!UV, `${name} has UVs`)) {
    let good = true;
    P.forEach((p, k) => {
      const uE = xs[k] > 0 ? 1 : 0, vE = ys[k] > 0 ? 0 : 1;
      if (Math.abs(UV[k][0] - uE) > 1e-3 || Math.abs(UV[k][1] - vE) > 1e-3) good = false;
    });
    ok(good, `${name} UV u left->right, v bottom->top (glTF v flipped)`, UV.map(u => `(${u[0].toFixed(2)},${u[1].toFixed(2)})`).join(' '));
  }
  // facing the default camera (normal within 55 deg of the direction to the camera)
  const angAxis = deg(Math.acos(Math.max(-1, Math.min(1, dot(nn, toCam)))));
  const toC = nrm(sub(camPos, ctr)), angRay = deg(Math.acos(Math.max(-1, Math.min(1, dot(nn, toC)))));
  ok(angAxis <= 55, `${name} turned <= 55 deg from the camera direction`, `${angAxis.toFixed(1)} deg to the view axis (${angRay.toFixed(1)} deg to the ray from the default camera), normal ${B(nn)} (Blender), centre ${B(ctr)}`);
  warn(angRay <= 60, `${name} ray angle <= 60 deg`);
  // offset in front of its own body: first hit straight behind the face
  const skipSelf = new Set([i]);
  const back = [];
  for (const [a, b, c, j] of occ) if (j !== i && ancestors(i).some(an => ancestors(j).includes(an) || j === an)) back.push([a, b, c, j]);
  let gap = Infinity;
  for (const [a, b, c] of back) {
    const e1 = sub(b, a), e2 = sub(c, a), d = scl(nn, -1), p = cross(d, e2), det = dot(e1, p);
    if (Math.abs(det) < 1e-12) continue;
    const inv = 1 / det, s = sub(ctr, a), u = dot(s, p) * inv; if (u < 0 || u > 1) continue;
    const q = cross(s, e1), v = dot(d, q) * inv; if (v < 0 || u + v > 1) continue;
    const t = dot(e2, q) * inv; if (t > 0 && t < gap) gap = t;
  }
  ok(gap >= 0.0029 && gap <= 0.0051, `${name} sits 3-5 mm in front of its body`, gap === Infinity ? 'no body behind' : `${(gap * 1000).toFixed(1)} mm`);
  // visibility from the default camera: 3x3 inset samples
  let vis = 0, blockers = new Set();
  for (const fx of [-.38, 0, .38]) for (const fy of [-.38, 0, .38]) {
    const p = add(add(ctr, scl(right, fx * W)), [0, fy * H, 0]);
    const o = add(p, scl(nn, 0.01)), d = nrm(sub(camPos, o));
    const hit = rayHit(o, d, len(sub(camPos, o)), skipSelf);
    if (hit < 0) vis++; else blockers.add(gl.nodes[hit].name);
  }
  ok(vis === 9, `${name} visible from the default view`, `${vis}/9 samples` + (blockers.size ? ' blocked by ' + [...blockers].join(', ') : ''));
  return { ctr, nn, w, h };
}
const FACES = {};
for (const k of [1, 2, 3, 4, 5]) FACES['T' + k] = checkFace(`T${k}_Face`, 2.0, 1.0);
FACES.Stone = checkFace('Stone_Face', 3.2, 1.6);
FACES.Plaque = checkFace('Door_Plaque', 2.0, 1.0);

// ---------------------------------------------------------------- 3. door leaves
console.log('\n[door]');
const hinges = {};
for (const [name, sign] of [['Door_L', 1], ['Door_R', -1]]) {
  const i = node(name), n = gl.nodes[i];
  const r = n.rotation || [0, 0, 0, 1], s = n.scale || [1, 1, 1];
  ok(Math.abs(r[0]) + Math.abs(r[1]) + Math.abs(r[2]) < 1e-6 && s.every(v => Math.abs(v - 1) < 1e-6), `${name} has no rotation/scale`);
  // all ancestors must be unrotated too, so local == world orientation
  ok(ancestors(i).every(a => { const q = gl.nodes[a].rotation || [0, 0, 0, 1]; return Math.abs(q[0]) + Math.abs(q[1]) + Math.abs(q[2]) < 1e-6; }), `${name} ancestors unrotated`);
  const L = localVerts(i);
  const ys = L.map(p => p[1]), cx = L.reduce((a, p) => a + p[0], 0) / L.length, cz = L.reduce((a, p) => a + p[2], 0) / L.length;
  const along = nrm([cx, 0, cz]), across = cross([0, 1, 0], along);
  const a = L.map(p => dot(p, along)), c = L.map(p => dot(p, across));
  const minA = Math.min(...a), maxA = Math.max(...a), thick = Math.max(...c) - Math.min(...c);
  ok(Math.abs(Math.min(...ys)) < 0.01, `${name} origin at the leaf bottom`, `y ${f3(Math.min(...ys))}..${f3(Math.max(...ys))}`);
  ok(minA > -0.02 && Math.abs(maxA - 1.8) < 0.08, `${name} origin on the hinge line (leaf extends one way)`, `along ${f3(minA)}..${f3(maxA)} m, thickness ${f3(thick)} m`);
  const hp = posOf(name); hinges[name] = hp;
  // free edge after the engine's rotation (+100 deg for L, -100 deg for R about +Y)
  const th = sign * 100 * Math.PI / 180;
  const fe = scl(along, maxA), rot = [fe[0] * Math.cos(th) + fe[2] * Math.sin(th), 0, -fe[0] * Math.sin(th) + fe[2] * Math.cos(th)];
  const inward = -dot(rot, [toCam[0], 0, toCam[2]]) / Math.hypot(toCam[0], toCam[2]);
  ok(inward > 1.0, `${name} swings into the tower when rotated ${sign > 0 ? '+' : '-'}100 deg`, `free edge moves ${f2(inward)} m away from the camera`);
  // visibility of the closed leaf from the default view
  let vis = 0, blk = new Set();
  for (const fa of [.3, .6, .85]) for (const fy of [.25, .5, .75]) {
    const p = add(add(hp, scl(along, fa * maxA)), [0, fy * Math.max(...ys) * .85, 0]);
    const o = add(p, scl(nrm([toCam[0], 0, toCam[2]]), 0.15)), d = nrm(sub(camPos, o));
    const hit = rayHit(o, d, len(sub(camPos, o)), new Set([i]));
    if (hit < 0) vis++; else blk.add(gl.nodes[hit].name);
  }
  ok(vis >= 8, `${name} visible from the default view`, `${vis}/9 samples` + (blk.size ? ' blocked by ' + [...blk].join(', ') : ''));
}
ok(dot(hinges.Door_L, camRight) < dot(hinges.Door_R, camRight), 'Door_L is on the left, Door_R on the right (default view)');
const hw = len(sub(hinges.Door_L, hinges.Door_R));
ok(Math.abs(hw - 3.6) < 0.1, 'hinges 3.6 m apart (portal width)', `${f2(hw)} m; hinges ${B(hinges.Door_L)} ${B(hinges.Door_R)}`);

// ---------------------------------------------------------------- 4. lamp
console.log('\n[lamp]');
{
  const g = gl.nodes[node('Lamp_Glass')];
  ok(gl.meshes[g.mesh].primitives.every(p => matName(p.material) === 'LampGlass'), 'Lamp_Glass material LampGlass');
  const pool = gl.nodes[node('Lamp_Pool')];
  ok(gl.meshes[pool.mesh].primitives.every(p => matName(p.material) === 'LampPool'), 'Lamp_Pool material LampPool');
  const PT = trianglesOf(node('Lamp_Pool')).flatMap(t => [t[0], t[1], t[2]]);
  const pys = PT.map(p => p[1]), pxs = PT.map(p => p[0]), pzs = PT.map(p => p[2]);
  const rad = (Math.max(...pxs) - Math.min(...pxs)) / 2;
  ok(Math.max(...pys) - Math.min(...pys) < 1e-3, 'Lamp_Pool is flat');
  ok(Math.abs(rad - 2.2) < 0.3, 'Lamp_Pool radius ~2.2 m', f2(rad));
  var poolY = pys[0], poolC = [(Math.max(...pxs) + Math.min(...pxs)) / 2, poolY, (Math.max(...pzs) + Math.min(...pzs)) / 2];
  const lp = posOf('Lamp_Light'), gl_ = trianglesOf(node('Lamp_Glass')).flatMap(t => [t[0], t[1], t[2]]);
  const inside = [0, 1, 2].every(k => lp[k] >= Math.min(...gl_.map(p => p[k])) - 1e-3 && lp[k] <= Math.max(...gl_.map(p => p[k])) + 1e-3);
  ok(inside, 'Lamp_Light inside the glass', B(lp));
}

// ---------------------------------------------------------------- 5. Walk, markers and paths
console.log('\n[walk]');
for (const n of ['Walk', 'WalkLocked'])
  ok(gl.meshes[gl.nodes[node(n)].mesh].primitives.every(p => matName(p.material) === 'Walk'), `${n} material Walk`, `${trianglesOf(node(n)).length} triangles`);
function heightsAt(tris, x, z) {
  const hs = [];
  for (const [a, b, c] of tris) {
    const d = (b[2] - c[2]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[2] - c[2]);
    if (Math.abs(d) < 1e-12) continue;
    const l1 = ((b[2] - c[2]) * (x - c[0]) + (c[0] - b[0]) * (z - c[2])) / d;
    const l2 = ((c[2] - a[2]) * (x - c[0]) + (a[0] - c[0]) * (z - c[2])) / d, l3 = 1 - l1 - l2;
    if (l1 >= -1e-6 && l2 >= -1e-6 && l3 >= -1e-6) hs.push(l1 * a[1] + l2 * b[1] + l3 * c[1]);
  }
  return hs;
}
const WT = trianglesOf(node('Walk')), WL = trianglesOf(node('WalkLocked'));
const steep = WT.concat(WL).filter(([a, b, c]) => Math.abs(nrm(cross(sub(b, a), sub(c, a)))[1]) < 0.35).length;
ok(steep === 0, 'no steep Walk triangles (|n.y| >= 0.35)', `${steep}`);
const MARK = ['Spot_T1', 'Spot_T2', 'Spot_T3', 'Spot_T4', 'Spot_T5', 'Spot_Stone', 'Spot_Door', 'Spot_Lamp', 'Start'];
for (const m of MARK) {
  const p = posOf(m), hs = heightsAt(WT, p[0], p[2]);
  ok(hs.some(h => Math.abs(h - p[1]) < 0.06), `${m} on Walk`, `${B(p)} walk h ${hs.map(f3).join('/') || 'none'}`);
}
for (const n of Object.keys(byName).filter(n => /^Npc_\d+$/.test(n)).sort()) {      // optional townsfolk: on Walk or on an upper ledge
  const p = posOf(n), hs = heightsAt(WT, p[0], p[2]);
  warn(hs.some(h => Math.abs(h - p[1]) < 0.06) || p[1] > 10, `${n} on Walk or on an upper floor`, B(p));
}
{
  const p = posOf('Exit'), hs = heightsAt(WL, p[0], p[2]);
  ok(hs.some(h => Math.abs(h - p[1]) < 0.06), 'Exit on WalkLocked', `${B(p)}`);
  ok(!heightsAt(WT, p[0], p[2]).length, 'Exit not on Walk');
  const ins = -dot(sub(p, FACES.Plaque.ctr), [toCam[0], 0, toCam[2]]) / Math.hypot(toCam[0], toCam[2]);
  ok(ins > 2.5 && ins < 6, 'Exit ~4 m inside the portal', `${f2(ins)} m behind the portal face plane`);
}
{
  const hs = heightsAt(WT, poolC[0] + 1.5, poolC[2]).concat(heightsAt(WT, poolC[0] - 1.5, poolC[2]), heightsAt(WT, poolC[0], poolC[2] + 1.5), heightsAt(WT, poolC[0], poolC[2] - 1.5));
  ok(hs.length && hs.every(h => Math.abs(poolY - h - 0.02) < 0.006), 'Lamp_Pool 2 cm above the floor', hs.length ? `floor ${f3(hs[0])}, pool ${f3(poolY)}` : 'no floor found');
}
// spots in front of their objects (1.4-1.8 m), facing them
for (const [spot, face] of [['Spot_T1', 'T1'], ['Spot_T2', 'T2'], ['Spot_T3', 'T3'], ['Spot_T4', 'T4'], ['Spot_T5', 'T5'], ['Spot_Stone', 'Stone'], ['Spot_Door', 'Plaque']]) {
  const p = posOf(spot), F = FACES[face], d = sub([p[0], 0, p[2]], [F.ctr[0], 0, F.ctr[2]]);
  const fwd = dot(d, F.nn), side = Math.abs(dot(d, cross([0, 1, 0], F.nn)));
  ok(fwd >= 1.3 && fwd <= 2.3 && side < 0.6, `${spot} in front of ${face}`, `${f2(fwd)} m out, ${f2(side)} m to the side`);
  if (face.startsWith('T')) {
    const fl = p[1], bot = F.ctr[1] - 0.5 - fl, top = F.ctr[1] + 0.5 - fl;
    ok(bot >= 1.25 && top <= 2.35, `${face} mounted 1.3-2.3 m above the floor`, `${f2(bot)}..${f2(top)} m`);
  }
}
{
  const p = posOf('Spot_Lamp'), lc = posOf('Lamp'), d = Math.hypot(p[0] - lc[0], p[2] - lc[2]);
  ok(d >= 1.2 && d <= 2.0, 'Spot_Lamp 1.4-1.8 m from the lamp', f2(d));
  const t2 = FACES.T2.ctr, dl = Math.hypot(lc[0] - t2[0], lc[2] - t2[2]);
  ok(dl < 6, 'Lamp near T2', `${f2(dl)} m`);
}

// grid navigation like the engine (0.25 m cells, maxStep 0.3, erosion 0.3 m) + line-of-sight smoothing
const CELL = 0.25;
let xmin = Infinity, xmax = -Infinity, zmin = Infinity, zmax = -Infinity;
for (const t of WT) for (const p of t.slice(0, 3)) { xmin = Math.min(xmin, p[0]); xmax = Math.max(xmax, p[0]); zmin = Math.min(zmin, p[2]); zmax = Math.max(zmax, p[2]); }
const NX = Math.ceil((xmax - xmin) / CELL) + 1, NZ = Math.ceil((zmax - zmin) / CELL) + 1;
const H = new Float32Array(NX * NZ).fill(NaN);
for (const [a, b, c] of WT) {             // rasterise each triangle's cells
  const x0 = Math.floor((Math.min(a[0], b[0], c[0]) - xmin) / CELL), x1 = Math.ceil((Math.max(a[0], b[0], c[0]) - xmin) / CELL);
  const z0 = Math.floor((Math.min(a[2], b[2], c[2]) - zmin) / CELL), z1 = Math.ceil((Math.max(a[2], b[2], c[2]) - zmin) / CELL);
  for (let ix = Math.max(0, x0); ix <= Math.min(NX - 1, x1); ix++) for (let iz = Math.max(0, z0); iz <= Math.min(NZ - 1, z1); iz++) {
    const x = xmin + (ix + .5) * CELL, z = zmin + (iz + .5) * CELL, hs = heightsAt([[a, b, c]], x, z);
    if (hs.length) { const k = ix * NZ + iz; H[k] = isNaN(H[k]) ? hs[0] : Math.max(H[k], hs[0]); }
  }
}
const ER = new Uint8Array(NX * NZ);       // eroded walkable mask
for (let ix = 1; ix < NX - 1; ix++) for (let iz = 1; iz < NZ - 1; iz++) {
  const h = H[ix * NZ + iz]; if (isNaN(h)) continue;
  let good = true;
  for (let dx = -1; dx <= 1 && good; dx++) for (let dz = -1; dz <= 1; dz++) { const g = H[(ix + dx) * NZ + iz + dz]; if (isNaN(g) || Math.abs(g - h) > 0.3) { good = false; break; } }
  ER[ix * NZ + iz] = good ? 1 : 0;
}
const cellOf = p => [Math.floor((p[0] - xmin) / CELL), Math.floor((p[2] - zmin) / CELL)];
function nearestFree(c) {
  for (let r = 0; r < 4; r++) for (let dx = -r; dx <= r; dx++) for (let dz = -r; dz <= r; dz++) { const k = (c[0] + dx) * NZ + c[1] + dz; if (ER[k]) return [c[0] + dx, c[1] + dz]; }
  return null;
}
function dijkstra(src) {
  const D = new Float64Array(NX * NZ).fill(Infinity), PR = new Int32Array(NX * NZ).fill(-1);
  const s = src[0] * NZ + src[1]; D[s] = 0;
  const heap = [[0, s]];
  const push = (e) => { heap.push(e); let i = heap.length - 1; while (i > 0) { const p = (i - 1) >> 1; if (heap[p][0] <= heap[i][0]) break; [heap[p], heap[i]] = [heap[i], heap[p]]; i = p; } };
  const pop = () => { const top = heap[0], last = heap.pop(); if (heap.length) { heap[0] = last; let i = 0; for (;;) { const l = 2 * i + 1, r = l + 1; let m = i; if (l < heap.length && heap[l][0] < heap[m][0]) m = l; if (r < heap.length && heap[r][0] < heap[m][0]) m = r; if (m === i) break; [heap[m], heap[i]] = [heap[i], heap[m]]; i = m; } } return top; };
  while (heap.length) {
    const [d, k] = pop(); if (d > D[k]) continue;
    const ix = Math.floor(k / NZ), iz = k % NZ;
    for (let dx = -1; dx <= 1; dx++) for (let dz = -1; dz <= 1; dz++) {
      if (!dx && !dz) continue;
      const jx = ix + dx, jz = iz + dz, j = jx * NZ + jz;
      if (jx < 0 || jz < 0 || jx >= NX || jz >= NZ || !ER[j]) continue;
      if (dx && dz && (!ER[ix * NZ + jz] || !ER[jx * NZ + iz])) continue;
      if (Math.abs(H[j] - H[k]) > 0.3) continue;
      const nd = d + CELL * Math.hypot(dx, dz);
      if (nd < D[j]) { D[j] = nd; PR[j] = k; push([nd, j]); }
    }
  }
  return { D, PR };
}
function losFree(a, b) {                   // grid line walk between two cells
  const n = Math.ceil(Math.hypot(b[0] - a[0], b[1] - a[1]) * 2) + 1;
  let prev = H[a[0] * NZ + a[1]];
  for (let s = 1; s <= n; s++) {
    const x = Math.round(a[0] + (b[0] - a[0]) * s / n), z = Math.round(a[1] + (b[1] - a[1]) * s / n), k = x * NZ + z;
    if (!ER[k] || Math.abs(H[k] - prev) > 0.3) return false;
    prev = H[k];
  }
  return true;
}
function pathLen(PR, k) {
  const cells = []; for (let c = k; c >= 0; c = PR[c]) cells.push([Math.floor(c / NZ), c % NZ]);
  let L = 0, i = 0;
  while (i < cells.length - 1) {
    let j = cells.length - 1;
    while (j > i + 1 && !losFree(cells[i], cells[j])) j--;
    const a = cells[i], b = cells[j];
    L += Math.hypot((b[0] - a[0]) * CELL, (b[1] - a[1]) * CELL, H[b[0] * NZ + b[1]] - H[a[0] * NZ + a[1]]);
    i = j;
  }
  return L;
}
{
  const s0 = nearestFree(cellOf(posOf('Spot_Stone')));
  ok(!!s0, 'Spot_Stone on the eroded nav grid');
  if (s0) {
    const { D, PR } = dijkstra(s0);
    if (process.env.DEBUG_NAV) {
      let nh = 0, ne = 0, nr = 0; for (let k = 0; k < NX * NZ; k++) { if (!isNaN(H[k])) nh++; if (ER[k]) ne++; if (D[k] < Infinity) nr++; }
      console.log('  nav grid', NX, NZ, 'walk cells', nh, 'eroded', ne, 'reached', nr, 'src', s0, 'h', H[s0[0] * NZ + s0[1]]);
      for (let dz = 6; dz >= -6; dz--) { let row = ''; for (let dx = -12; dx <= 12; dx++) { const k = (s0[0] + dx) * NZ + s0[1] + dz; row += isNaN(H[k]) ? ' .  ' : (ER[k] ? '' : '!') + H[k].toFixed(2).slice(0, 4) + ' '; } console.log('   ' + row); }
    }
    for (const m of MARK.filter(m => m !== 'Spot_Stone')) {
      const c = nearestFree(cellOf(posOf(m)));
      if (!c || D[c[0] * NZ + c[1]] === Infinity) { ok(false, `path Spot_Stone -> ${m}`, 'unreachable'); continue; }
      const L = pathLen(PR, c[0] * NZ + c[1]);
      if (m === 'Start') ok(true, `path Spot_Stone -> Start`, `${f2(L)} m`);
      else ok(L <= 18.5, `path Spot_Stone -> ${m} <= ~18 m`, `${f2(L)} m`);
    }
  }
}

// ---------------------------------------------------------------- 6. sun and view
console.log('\n[sun & view]');
{
  const s = posOf('Sun_Dir'), sb = [s[0], -s[2], s[1]], L = len(sb), u = scl(sb, 1 / L);
  ok(Math.abs(L - 10) < 0.5, 'Sun_Dir at (to-sun x 10)', `${B(s)} |s| = ${f2(L)}`);
  ok(Math.abs(u[0] + .35) < .05 && Math.abs(u[1] - .25) < .05 && Math.abs(u[2] - .90) < .05, 'Sun_Dir ~ (-0.35, 0.25, 0.90) normalised', `(${u.map(f3).join(', ')})`);
  ok(typeof DIST === 'number' && DIST > 60 && DIST < 160, 'View_Default has extras.dist', `${DIST} m, look-at ${B(viewT)}`);
}

// ---------------------------------------------------------------- 7. materials, budgets
console.log('\n[materials]');
const HEX = { Stone: 'F4F2EE', StoneMid: 'DCD7E4', StoneShade: 'B3AACB', Trim: 'CFC0B6', TrimDark: 'B9998F', Umber: '7E6A6E', Terracotta: 'C4583F',
  Coral: 'E07F64', Saffron: 'E3AE4C', Teal: '1F6B70', TealLight: '3E9898', Aqua: 'A8D5D0', Water: 'A8D5D0', Indigo: '35457E', Lavender: 'A79FC6',
  Green: '3D6B57', GreenMid: '5F8F6A', GreenLight: 'A8C48C', Cloud: 'FFFFFF', CloudShade: 'D9D5E8', Ink: '2A2440' };
const toS = c => Math.round(255 * (c <= 0.0031308 ? 12.92 * c : 1.055 * Math.pow(c, 1 / 2.4) - 0.055));
for (const m of gl.materials) {
  if (!(m.name in HEX)) { if (!['Face', 'LampGlass', 'LampPool', 'Walk'].includes(m.name)) warn(false, `material ${m.name} is not a palette role`); continue; }
  const f = (m.pbrMetallicRoughness && m.pbrMetallicRoughness.baseColorFactor) || [1, 1, 1, 1];
  const got = f.slice(0, 3).map(toS), want = [0, 2, 4].map(k => parseInt(HEX[m.name].slice(k, k + 2), 16));
  ok(got.every((g, k) => Math.abs(g - want[k]) <= 1), `material ${m.name} = #${HEX[m.name]}`, '#' + got.map(v => v.toString(16).padStart(2, '0').toUpperCase()).join(''));
}
console.log('\n[budgets]');
let tris = 0, meshNodes = 0;
gl.nodes.forEach(n => {
  if (n.mesh === undefined) return; meshNodes++;
  for (const pr of gl.meshes[n.mesh].primitives) tris += (pr.indices !== undefined ? gl.accessors[pr.indices].count : gl.accessors[pr.attributes.POSITION].count) / 3;
});
ok(tris <= 150000, 'triangles <= 150k', `${tris}`);
ok(meshNodes < 400 && gl.meshes.length < 400, 'meshes < 400', `${gl.meshes.length} meshes, ${meshNodes} mesh nodes`);
ok(size < 6 * 1048576, 'file < 6 MB', `${(size / 1048576).toFixed(2)} MB`);
ok(!(gl.extensionsUsed || []).includes('KHR_draco_mesh_compression'), 'no Draco');

console.log(`\n${fails ? fails + ' FAIL' : 'PASS'}${warns ? ', ' + warns + ' warnings' : ''}`);
process.exit(fails ? 1 : 0);
