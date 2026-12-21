// Navigation on the invisible Walk / WalkLocked meshes.
// The walk triangles are rasterised onto a 0.25 m grid (equivalent to a downward raycast at every
// cell centre, but without a BVH). A cell may hold several height layers (bridges, overlaps).
// Neighbours connect when |dh| <= maxStep. Nodes closer than the character radius to a hole or an
// unconnected edge are removed (erosion). Paths: A* on 8 neighbours (no corner cutting), then
// string pulling with line-of-sight checks that follow the surface height.
import * as THREE from 'three';

const DIRS = [[1, 0], [-1, 0], [0, 1], [0, -1], [1, 1], [1, -1], [-1, 1], [-1, -1]];
const DIAG_REQ = { 4: [0, 2], 5: [0, 3], 6: [1, 2], 7: [1, 3] };

export class NavGrid {
  constructor({ cell = 0.25, radius = 0.3, maxStep = 0.3, merge = 0.6, tol = 0.08 } = {}) {
    Object.assign(this, { cell, radius, maxStep, merge, tol });   // tol: cell centres this close outside a triangle still count (bridges hairline gaps)
    this.open = false;
  }

  /** meshes: arrays of THREE.Mesh (world matrices must be current) */
  build(walk, locked) {
    const t0 = performance.now();
    const tris = [];
    const v = [new THREE.Vector3(), new THREE.Vector3(), new THREE.Vector3()];
    const box = new THREE.Box3();
    const collect = (mesh, isLocked) => {
      const g = mesh.geometry, pos = g.attributes.position, idx = g.index;
      const n = idx ? idx.count : pos.count;
      for (let i = 0; i < n; i += 3) {
        for (let k = 0; k < 3; k++) {
          const vi = idx ? idx.getX(i + k) : i + k;
          v[k].fromBufferAttribute(pos, vi).applyMatrix4(mesh.matrixWorld);
          box.expandByPoint(v[k]);
        }
        tris.push(v[0].x, v[0].y, v[0].z, v[1].x, v[1].y, v[1].z, v[2].x, v[2].y, v[2].z, isLocked ? 1 : 0);
      }
    };
    for (const m of walk) collect(m, false);
    for (const m of locked) collect(m, true);
    if (!tris.length) throw new Error('nav: no walk triangles');
    const c = this.cell;
    this.ox = box.min.x - c; this.oz = box.min.z - c;
    this.nx = Math.ceil((box.max.x - box.min.x) / c) + 3;
    this.nz = Math.ceil((box.max.z - box.min.z) / c) + 3;
    this.bounds = box.clone();
    const NC = this.nx * this.nz;
    this.first = new Int32Array(NC).fill(-1);
    let cap = NC + 1024, N = 0;
    let nCell = new Int32Array(cap), nH = new Float32Array(cap), nLock = new Uint8Array(cap), nNext = new Int32Array(cap);
    const grow = () => {
      cap *= 2;
      const a = new Int32Array(cap); a.set(nCell); nCell = a;
      const b = new Float32Array(cap); b.set(nH); nH = b;
      const d = new Uint8Array(cap); d.set(nLock); nLock = d;
      const e = new Int32Array(cap); e.set(nNext); nNext = e;
    };
    const add = (ci, h, lk) => {
      for (let n = this.first[ci]; n !== -1; n = nNext[n]) {
        if (Math.abs(nH[n] - h) < this.merge) { if (h > nH[n]) nH[n] = h; if (!lk) nLock[n] = 0; return; }
      }
      if (N >= cap) grow();
      nCell[N] = ci; nH[N] = h; nLock[N] = lk; nNext[N] = this.first[ci]; this.first[ci] = N; N++;
    };
    // rasterise every triangle that is not steep
    for (let t = 0; t < tris.length; t += 10) {
      const ax = tris[t], ay = tris[t + 1], az = tris[t + 2], bx = tris[t + 3], by = tris[t + 4], bz = tris[t + 5];
      const cx = tris[t + 6], cy = tris[t + 7], cz = tris[t + 8], lk = tris[t + 9];
      const det = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
      if (Math.abs(det) < 1e-9) continue;                           // vertical or degenerate
      // reject steep triangles (|normal.y| small)
      const ux = bx - ax, uy = by - ay, uz = bz - az, wx = cx - ax, wy = cy - ay, wz = cz - az;
      const nx = uy * wz - uz * wy, ny = uz * wx - ux * wz, nz = ux * wy - uy * wx;
      if (Math.abs(ny) / Math.hypot(nx, ny, nz) < 0.35) continue;
      const tol = this.tol, ad = Math.abs(det);
      const i0 = Math.max(0, Math.floor((Math.min(ax, bx, cx) - tol - this.ox) / c - .5));
      const i1 = Math.min(this.nx - 1, Math.ceil((Math.max(ax, bx, cx) + tol - this.ox) / c - .5));
      const j0 = Math.max(0, Math.floor((Math.min(az, bz, cz) - tol - this.oz) / c - .5));
      const j1 = Math.min(this.nz - 1, Math.ceil((Math.max(az, bz, cz) + tol - this.oz) / c - .5));
      // barycentric slack equal to `tol` metres from each edge
      const e1 = Math.hypot(bx - cx, bz - cz) / ad * tol + 1e-7, e2 = Math.hypot(cx - ax, cz - az) / ad * tol + 1e-7, e3 = Math.hypot(ax - bx, az - bz) / ad * tol + 1e-7;
      for (let i = i0; i <= i1; i++) {
        const px = this.ox + (i + .5) * c;
        for (let j = j0; j <= j1; j++) {
          const pz = this.oz + (j + .5) * c;
          const l1 = ((bz - cz) * (px - cx) + (cx - bx) * (pz - cz)) / det;
          const l2 = ((cz - az) * (px - cx) + (ax - cx) * (pz - cz)) / det;
          const l3 = 1 - l1 - l2;
          if (l1 < -e1 || l2 < -e2 || l3 < -e3) continue;
          const w1 = Math.max(0, l1), w2 = Math.max(0, l2), w3 = Math.max(0, l3), ws = w1 + w2 + w3;
          add(i + j * this.nx, (w1 * ay + w2 * by + w3 * cy) / ws, lk);
        }
      }
    }
    this.N = N;
    this.nCell = nCell.subarray(0, N); this.nH = nH.subarray(0, N); this.nLock = nLock.subarray(0, N); this.nNext = nNext.subarray(0, N);
    // neighbour table
    const nbr = this.nbr = new Int32Array(N * 8).fill(-1);
    for (let n = 0; n < N; n++) {
      const ci = this.nCell[n], i = ci % this.nx, j = (ci / this.nx) | 0, h = this.nH[n];
      for (let d = 0; d < 8; d++) {
        const ii = i + DIRS[d][0], jj = j + DIRS[d][1];
        if (ii < 0 || jj < 0 || ii >= this.nx || jj >= this.nz) continue;
        let best = -1, bd = this.maxStep + 1e-4;
        for (let m = this.first[ii + jj * this.nx]; m !== -1; m = this.nNext[m]) {
          const dh = Math.abs(this.nH[m] - h);
          if (dh <= bd) { bd = dh; best = m; }
        }
        nbr[n * 8 + d] = best;
      }
    }
    // erosion: every grid square touched by the character's disc must be connected surface
    const R = this.radius, offs = [];
    const reach = Math.ceil(R / c + .5);
    for (let di = -reach; di <= reach; di++) for (let dj = -reach; dj <= reach; dj++) {
      if (!di && !dj) continue;
      const ex = Math.max(0, Math.abs(di) - .5) * c, ez = Math.max(0, Math.abs(dj) - .5) * c;
      if (ex * ex + ez * ez < R * R) offs.push([di, dj]);
    }
    this.clearOpen = new Uint8Array(N); this.clearClosed = new Uint8Array(N);
    for (let n = 0; n < N; n++) {
      let okOpen = 1, okClosed = this.nLock[n] ? 0 : 1;
      for (const [di, dj] of offs) {
        const m = this.follow(n, di, dj);
        if (m < 0) { okOpen = 0; okClosed = 0; break; }
        if (this.nLock[m]) okClosed = 0;
      }
      this.clearOpen[n] = okOpen; this.clearClosed[n] = okClosed;
    }
    this.g = new Float32Array(N); this.came = new Int32Array(N); this.stamp = new Uint32Array(N); this.shut = new Uint32Array(N); this.gen = 0;
    this.buildMs = performance.now() - t0;
    return this;
  }

  /** neighbour node reached by stepping di cells in x and dj in z (diagonals first), or -1 */
  follow(n, di, dj) {
    let m = n;
    while (m >= 0 && (di || dj)) {
      const sx = Math.sign(di), sz = Math.sign(dj);
      let d;
      if (sx && sz) d = sx > 0 ? (sz > 0 ? 4 : 5) : (sz > 0 ? 6 : 7);
      else if (sx) d = sx > 0 ? 0 : 1;
      else d = sz > 0 ? 2 : 3;
      m = this.nbr[m * 8 + d];
      di -= sx; dj -= sz;
    }
    return m;
  }

  setOpen(open) { this.open = !!open; }
  usable(n) { return n >= 0 && (this.open ? this.clearOpen[n] : this.clearClosed[n]) === 1; }
  cellOf(x, z) {
    const i = Math.floor((x - this.ox) / this.cell), j = Math.floor((z - this.oz) / this.cell);
    if (i < 0 || j < 0 || i >= this.nx || j >= this.nz) return -1;
    return i + j * this.nx;
  }
  nodePos(n, out = new THREE.Vector3()) {
    const ci = this.nCell[n];
    return out.set(this.ox + ((ci % this.nx) + .5) * this.cell, this.nH[n], this.oz + (((ci / this.nx) | 0) + .5) * this.cell);
  }
  /** the layer at (x,z) closest in height to y (within tol), optionally usable only */
  nodeAt(x, z, y, tol = 0.6, needUsable = true) {
    const ci = this.cellOf(x, z); if (ci < 0) return -1;
    let best = -1, bd = tol;
    for (let n = this.first[ci]; n !== -1; n = this.nNext[n]) {
      if (needUsable && !this.usable(n)) continue;
      const d = Math.abs(this.nH[n] - y);
      if (d <= bd) { bd = d; best = n; }
    }
    return best;
  }
  /** nearest usable node to p (score = horizontal distance + height mismatch) */
  nearest(p, maxR = 3, heightWeight = 2) {
    const c = this.cell, i0 = Math.floor((p.x - this.ox) / c), j0 = Math.floor((p.z - this.oz) / c);
    const r = Math.ceil(maxR / c);
    let best = -1, bs = Infinity;
    for (let di = -r; di <= r; di++) {
      const i = i0 + di; if (i < 0 || i >= this.nx) continue;
      for (let dj = -r; dj <= r; dj++) {
        const j = j0 + dj; if (j < 0 || j >= this.nz) continue;
        const dx = this.ox + (i + .5) * c - p.x, dz = this.oz + (j + .5) * c - p.z;
        const h2 = dx * dx + dz * dz; if (h2 > maxR * maxR) continue;
        for (let n = this.first[i + j * this.nx]; n !== -1; n = this.nNext[n]) {
          if (!this.usable(n)) continue;
          const dy = (this.nH[n] - p.y) * heightWeight, s = h2 + dy * dy;
          if (s < bs) { bs = s; best = n; }
        }
      }
    }
    return best;
  }

  /** A*: returns node list or null */
  astar(s, goal) {
    if (s < 0 || goal < 0) return null;
    if (s === goal) return [s];
    const gen = ++this.gen, c = this.cell;
    const gx = this.nCell[goal] % this.nx, gz = (this.nCell[goal] / this.nx) | 0, gh = this.nH[goal];
    const H = n => {
      const ci = this.nCell[n], dx = Math.abs(ci % this.nx - gx), dz = Math.abs(((ci / this.nx) | 0) - gz);
      return (Math.max(dx, dz) + 0.41421356 * Math.min(dx, dz)) * c + Math.abs(this.nH[n] - gh) * 0.3;
    };
    const heap = new Heap();
    this.g[s] = 0; this.came[s] = -1; this.stamp[s] = gen; heap.push(s, H(s));
    let iter = 0;
    while (heap.size) {
      const n = heap.pop();
      if (n === goal) break;
      if (this.shut[n] === gen) continue;
      this.shut[n] = gen;
      if (++iter > 400000) return null;
      for (let d = 0; d < 8; d++) {
        const m = this.nbr[n * 8 + d];
        if (m < 0 || !this.usable(m) || this.shut[m] === gen) continue;
        if (d >= 4) { const r = DIAG_REQ[d]; if (!this.usable(this.nbr[n * 8 + r[0]]) || !this.usable(this.nbr[n * 8 + r[1]])) continue; }
        const g = this.g[n] + (d >= 4 ? 1.41421356 : 1) * c + Math.abs(this.nH[m] - this.nH[n]) * 0.3;
        if (this.stamp[m] !== gen || g < this.g[m]) {
          this.stamp[m] = gen; this.g[m] = g; this.came[m] = n; heap.push(m, g + H(m));
        }
      }
    }
    if (this.stamp[goal] !== gen) return null;
    const out = [];
    for (let n = goal; n !== -1; n = this.came[n]) out.push(n);
    return out.reverse();
  }

  /** walk the straight segment a->b on the surface; returns false if it leaves usable ground */
  lineClear(a, b) {
    const dx = b.x - a.x, dz = b.z - a.z, L = Math.hypot(dx, dz);
    const steps = Math.max(1, Math.ceil(L / (this.cell * 0.4)));
    let y = a.y;
    for (let k = 1; k <= steps; k++) {
      const t = k / steps, x = a.x + dx * t, z = a.z + dz * t;
      const n = this.nodeAt(x, z, y, this.maxStep + 1e-3, true);
      if (n < 0) return false;
      y = this.nH[n];
    }
    return true;
  }

  /** from/to: THREE.Vector3 (to may be off-grid; it is snapped). Returns {points, goalNode} or null */
  findPath(from, to, { snapR = 3 } = {}) {
    let s = this.nodeAt(from.x, from.z, from.y, 0.8, true);
    if (s < 0) s = this.nearest(from, 2);
    const g = this.nearest(to, snapR);
    if (s < 0 || g < 0) return null;
    const nodes = this.astar(s, g);
    if (!nodes) return null;
    const pts = nodes.map(n => this.nodePos(n));
    // start from the real position when it is on usable ground
    if (this.nodeAt(from.x, from.z, from.y, 0.8, true) >= 0) pts[0] = new THREE.Vector3(from.x, this.nH[s], from.z);
    // end exactly on the requested point when it is usable
    const exact = this.nodeAt(to.x, to.z, to.y, 0.6, true);
    if (exact === g) pts[pts.length - 1] = new THREE.Vector3(to.x, this.nH[g], to.z);
    // string pulling
    const out = [pts[0]];
    let anchor = 0;
    for (let k = 2; k < pts.length; k++) {
      if (!this.lineClear(pts[anchor], pts[k])) { out.push(pts[k - 1]); anchor = k - 1; }
    }
    if (pts.length > 1) out.push(pts[pts.length - 1]);
    return { points: out, goalNode: g, nodes: nodes.length };
  }

  /** smooth surface height at (x,z) near height y */
  heightAt(x, z, y) {
    const c = this.cell, fx = (x - this.ox) / c - .5, fz = (z - this.oz) / c - .5;
    const i = Math.floor(fx), j = Math.floor(fz), tx = fx - i, tz = fz - j;
    let acc = 0, wsum = 0;
    for (const [di, dj, w] of [[0, 0, (1 - tx) * (1 - tz)], [1, 0, tx * (1 - tz)], [0, 1, (1 - tx) * tz], [1, 1, tx * tz]]) {
      const ii = i + di, jj = j + dj;
      if (ii < 0 || jj < 0 || ii >= this.nx || jj >= this.nz) continue;
      let best = -1, bd = 0.45;
      for (let n = this.first[ii + jj * this.nx]; n !== -1; n = this.nNext[n]) {
        const d = Math.abs(this.nH[n] - y); if (d < bd) { bd = d; best = n; }
      }
      if (best >= 0 && w > 1e-6) { acc += this.nH[best] * w; wsum += w; }
    }
    if (wsum > 0) return acc / wsum;
    // nothing within reach of the hint: take the nearest layer of the own cell rather than keeping a stale height
    const ci = this.cellOf(x, z);
    let best = -1, bd = Infinity;
    if (ci >= 0) for (let n = this.first[ci]; n !== -1; n = this.nNext[n]) { const d = Math.abs(this.nH[n] - y); if (d < bd) { bd = d; best = n; } }
    return best >= 0 ? this.nH[best] : y;
  }

  stats() {
    let usableOpen = 0, usableClosed = 0, locked = 0;
    for (let n = 0; n < this.N; n++) { usableOpen += this.clearOpen[n]; usableClosed += this.clearClosed[n]; locked += this.nLock[n]; }
    return { nodes: this.N, usableOpen, usableClosed, locked, nx: this.nx, nz: this.nz, ms: Math.round(this.buildMs) };
  }
}

class Heap {
  constructor() { this.k = []; this.v = []; }
  get size() { return this.k.length; }
  push(node, pri) {
    const k = this.k, v = this.v; let i = k.length; k.push(node); v.push(pri);
    while (i > 0) { const p = (i - 1) >> 1; if (v[p] <= v[i]) break; [k[p], k[i]] = [k[i], k[p]]; [v[p], v[i]] = [v[i], v[p]]; i = p; }
  }
  pop() {
    const k = this.k, v = this.v, top = k[0], lk = k.pop(), lv = v.pop();
    if (k.length) {
      k[0] = lk; v[0] = lv; let i = 0;
      for (;;) {
        const l = 2 * i + 1, r = l + 1; let m = i;
        if (l < k.length && v[l] < v[m]) m = l;
        if (r < k.length && v[r] < v[m]) m = r;
        if (m === i) break;
        [k[m], k[i]] = [k[i], k[m]]; [v[m], v[i]] = [v[i], v[m]]; i = m;
      }
    }
    return top;
  }
}
