// Decipher Tower 3D · walking checks against the raw Walk / WalkLocked triangles.
// The engine plans paths on its own 0.25 m nav grid; these checks do not trust that grid. They take the
// GLB's walk triangles (world.debug.walkTris(), three.js world coordinates, y up) and verify:
//   - checkPath: every planned path (world.debug.walkLog()) stays on the walk surface, sampled every 5 cm,
//     following the surface height continuously (so stairs must be climbable as ramps, steps <= 0.35 m),
//     keeps a small margin (12 cm) from holes and edges (walls, columns, balustrades, terrace edges),
//     and never touches WalkLocked while the door is shut;
//   - checkTrace: the character's feet, sampled every rendered frame (world.debug.trace()), sit on the
//     surface (no floating or sinking) and are never on WalkLocked-only ground while the door is shut.
'use strict';

const CELL = 1;          // metres, XZ bucket size of the triangle index

/** flat [x,y,z]*3 per triangle -> index for height queries */
function buildIndex(flat) {
  const tris = [], buckets = new Map();
  for (let i = 0; i + 8 < flat.length; i += 9) {
    const t = flat.slice(i, i + 9);
    const ax = t[0], az = t[2], bx = t[3], bz = t[5], cx = t[6], cz = t[8];
    const det = (bz - cz) * (ax - cx) + (cx - bx) * (az - cz);
    if (Math.abs(det) < 1e-9) continue;   // vertical or degenerate: not walkable
    const ti = tris.length;
    tris.push({ t, det, e: [Math.hypot(bx - cx, bz - cz), Math.hypot(cx - ax, cz - az), Math.hypot(ax - bx, az - bz)] });
    const i0 = Math.floor(Math.min(ax, bx, cx) / CELL), i1 = Math.floor(Math.max(ax, bx, cx) / CELL);
    const j0 = Math.floor(Math.min(az, bz, cz) / CELL), j1 = Math.floor(Math.max(az, bz, cz) / CELL);
    for (let i = i0; i <= i1; i++) for (let j = j0; j <= j1; j++) {
      const k = i + ',' + j; if (!buckets.has(k)) buckets.set(k, []); buckets.get(k).push(ti);
    }
  }
  return { tris, buckets, n: tris.length };
}

/** surface heights of the triangles that contain (x, z), with `eps` metres of slack at the edges */
function heights(ix, x, z, eps = 0.02) {
  const list = ix.buckets.get(Math.floor(x / CELL) + ',' + Math.floor(z / CELL));
  const out = [];
  if (!list) return out;
  for (const ti of list) {
    const { t, det, e } = ix.tris[ti];
    const ax = t[0], ay = t[1], az = t[2], bx = t[3], by = t[4], bz = t[5], cx = t[6], cy = t[7], cz = t[8];
    const l1 = ((bz - cz) * (x - cx) + (cx - bx) * (z - cz)) / det;
    const l2 = ((cz - az) * (x - cx) + (ax - cx) * (z - cz)) / det;
    const l3 = 1 - l1 - l2;
    const ad = Math.abs(det);
    if (l1 < -e[0] / ad * eps || l2 < -e[1] / ad * eps || l3 < -e[2] / ad * eps) continue;
    const w1 = Math.max(0, l1), w2 = Math.max(0, l2), w3 = Math.max(0, l3), ws = w1 + w2 + w3;
    out.push((w1 * ay + w2 * by + w3 * cy) / ws);
  }
  return out;
}

/** the surface height nearest to y among the given indices, if within tol */
function nearest(ixs, x, z, y, tol, eps) {
  let best = null, bd = tol;
  for (const ix of ixs) for (const h of heights(ix, x, z, eps)) { const d = Math.abs(h - y); if (d <= bd) { bd = d; best = h; } }
  return best;
}

const PROBE_R = 0.12, PROBES = 8, STEP = 0.05, MAX_STEP_UP = 0.35;

/**
 * pts: [[x,y,z], ...] one planned path; door: was the door open when it was planned.
 * returns { samples, problems: [string] }
 */
function checkPath(pts, door, W) {
  const allowed = door ? [W.walk, W.locked] : [W.walk];
  const problems = [];
  let samples = 0;
  if (!pts || pts.length < 2) return { samples, problems };
  let y = nearest(allowed, pts[0][0], pts[0][2], pts[0][1], 0.3, 0.02);
  if (y == null) { problems.push(`start (${pts[0].map(v => v.toFixed(2))}) is not on ${door ? 'Walk/WalkLocked' : 'Walk'}`); return { samples, problems }; }
  let sinceProbe = 1e9;
  for (let s = 0; s + 1 < pts.length; s++) {
    const [x0, , z0] = pts[s], [x1, , z1] = pts[s + 1];
    const L = Math.hypot(x1 - x0, z1 - z0), n = Math.max(1, Math.ceil(L / STEP));
    for (let k = 1; k <= n; k++) {
      const x = x0 + (x1 - x0) * k / n, z = z0 + (z1 - z0) * k / n;
      samples++;
      const h = nearest(allowed, x, z, y, MAX_STEP_UP, 0.02);
      if (h == null) {
        const locked = !door && nearest([W.locked], x, z, y, MAX_STEP_UP, 0.02) != null;
        problems.push(`${locked ? 'enters WalkLocked while the door is shut' : 'leaves the walk surface'} at (${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)})`);
        return { samples, problems };
      }
      y = h;
      sinceProbe += L / n;
      if (sinceProbe >= 0.1) {
        sinceProbe = 0;
        for (let a = 0; a < PROBES; a++) {
          const ang = a / PROBES * Math.PI * 2, px = x + Math.cos(ang) * PROBE_R, pz = z + Math.sin(ang) * PROBE_R;
          if (nearest(allowed, px, pz, y, MAX_STEP_UP, 0.0) == null) {
            const locked = !door && nearest([W.locked], px, pz, y, MAX_STEP_UP, 0.02) != null;
            problems.push(`${locked ? 'comes within ' + PROBE_R + ' m of WalkLocked while the door is shut' : 'passes within ' + PROBE_R + ' m of a wall or an edge'} at (${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)})`);
            return { samples, problems };
          }
        }
      }
    }
  }
  const end = pts[pts.length - 1];
  if (Math.abs(y - end[1]) > 0.12) problems.push(`ends at surface height ${y.toFixed(2)} but the path says ${end[1].toFixed(2)}`);
  return { samples, problems };
}

/**
 * flat trace [x, y, z, doorOpen, ...] -> { samples, maxErr, problems }
 * the feet (y) must be within tol of the surface under them; door shut -> never on WalkLocked-only ground
 */
function checkTrace(flat, W, tol = 0.2) {
  const problems = [];
  let samples = 0, maxErr = 0;
  for (let i = 0; i + 3 < flat.length; i += 4) {
    const x = flat[i], y = flat[i + 1], z = flat[i + 2], door = flat[i + 3] === 1;
    samples++;
    const allowed = door ? [W.walk, W.locked] : [W.walk];
    const h = nearest(allowed, x, z, y, 1.0, 0.03);
    if (h == null) {
      const lockedOnly = !door && nearest([W.locked], x, z, y, 1.0, 0.0) != null;
      if (problems.length < 8) problems.push(`${lockedOnly ? 'on WalkLocked with the door shut' : 'off the walk surface'} at (${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)})`);
      continue;
    }
    const err = Math.abs(y - h); maxErr = Math.max(maxErr, err);
    if (err > tol && problems.length < 8) problems.push(`feet ${err.toFixed(2)} m ${y > h ? 'above' : 'below'} the surface at (${x.toFixed(2)}, ${y.toFixed(2)}, ${z.toFixed(2)})`);
  }
  return { samples, maxErr, problems };
}

/** convenience: index both meshes from world.debug.walkTris() */
function loadWalk(tris) { return { walk: buildIndex(tris.walk), locked: buildIndex(tris.locked) }; }

/** is (x,y,z) on WalkLocked-only ground (inside the portal)? */
function onLockedOnly(W, x, y, z) {
  return nearest([W.walk], x, z, y, 0.3, 0.0) == null && nearest([W.locked], x, z, y, 0.3, 0.02) != null;
}

module.exports = { buildIndex, heights, nearest, checkPath, checkTrace, loadWalk, onLockedOnly };
