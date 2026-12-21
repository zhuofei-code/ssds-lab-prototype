// Parses build/floor1.glb with three.js's GLTFLoader in node (no browser), the way web/world3d/index.js does,
// and prints what the engine will see: required names, userData.dist, world positions (three.js Y-up).
//   node scene/load_three.mjs [path]
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';
import * as THREE from 'three';
import { GLTFLoader } from 'three/addons/loaders/GLTFLoader.js';

const here = path.dirname(fileURLToPath(import.meta.url));
const file = process.argv[2] || path.join(here, '..', 'build', 'floor1.glb');
const buf = fs.readFileSync(file);
const ab = buf.buffer.slice(buf.byteOffset, buf.byteOffset + buf.byteLength);
const gltf = await new GLTFLoader().parseAsync(ab, '');
const root = gltf.scene;
root.updateMatrixWorld(true);

let fail = 0;
const need = ['T1', 'T2', 'T3', 'T4', 'T5', 'T1_Face', 'T2_Face', 'T3_Face', 'T4_Face', 'T5_Face', 'Stone', 'Stone_Face', 'Door', 'Door_L', 'Door_R',
  'Door_Plaque', 'Lamp', 'Lamp_Glass', 'Lamp_Light', 'Lamp_Pool', 'Spot_T1', 'Spot_T2', 'Spot_T3', 'Spot_T4', 'Spot_T5', 'Spot_Stone', 'Spot_Door',
  'Spot_Lamp', 'Start', 'Exit', 'Walk', 'WalkLocked', 'Sun_Dir', 'View_Default'];
for (const n of need) {
  const found = [];
  root.traverse(o => { if (o.name === n) found.push(o); });
  if (found.length !== 1) { fail++; console.log('FAIL', n, 'found', found.length, 'times'); }
}
const g = n => root.getObjectByName(n);
const v = o => o.getWorldPosition(new THREE.Vector3());
const fmt = p => `(${p.x.toFixed(2)}, ${p.y.toFixed(2)}, ${p.z.toFixed(2)})`;
console.log('View_Default', fmt(v(g('View_Default'))), 'userData', JSON.stringify(g('View_Default').userData));
if (!(g('View_Default').userData.dist > 0)) { fail++; console.log('FAIL View_Default.userData.dist'); }
console.log('Sun_Dir', fmt(v(g('Sun_Dir'))), '-> normalised', fmt(v(g('Sun_Dir')).normalize()));
for (const n of ['T1_Face', 'Stone_Face', 'Door_Plaque', 'Door_L', 'Door_R', 'Lamp_Glass', 'Lamp_Pool', 'Walk', 'WalkLocked']) {
  const o = g(n), mats = [];
  o.traverse(c => { if (c.isMesh) mats.push(c.material.name); });
  console.log(n.padEnd(12), o.type.padEnd(6), 'pos', fmt(v(o)), 'materials', [...new Set(mats)].join(','));
}
// door swing as the engine does it (rotation about Y through the origin)
for (const [n, a] of [['Door_L', 100], ['Door_R', -100]]) {
  const o = g(n), box0 = new THREE.Box3().setFromObject(o);
  o.rotation.y = THREE.MathUtils.degToRad(a); o.updateMatrixWorld(true);
  const box1 = new THREE.Box3().setFromObject(o);
  o.rotation.y = 0; o.updateMatrixWorld(true);
  const c0 = box0.getCenter(new THREE.Vector3()), c1 = box1.getCenter(new THREE.Vector3());
  const toCam = new THREE.Vector3(-1, 0, 1).normalize();          // Blender (-1,-1,0) -> three (-1, 0, 1)
  console.log(n, 'opened', a, 'deg: leaf centre moves', (-(c1.clone().sub(c0)).dot(toCam)).toFixed(2), 'm away from the camera');
  if ((c1.clone().sub(c0)).dot(toCam) > -0.5) { fail++; console.log('FAIL', n, 'does not swing into the tower'); }
}
let tris = 0, meshes = 0;
root.traverse(o => { if (o.isMesh) { meshes++; const gm = o.geometry; tris += (gm.index ? gm.index.count : gm.attributes.position.count) / 3; } });
console.log('three.js meshes', meshes, 'triangles', tris);
console.log(fail ? `${fail} FAIL` : 'three.js load OK');
process.exit(fail ? 1 : 0);
