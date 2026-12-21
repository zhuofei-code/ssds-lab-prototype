// Decipher Tower 3D · entry point.
// Loads the fonts and the inlined GLB, builds the world (the 3D engine, or the 2D stub when WebGL or
// the engine is not available), then hands it to the game. build.cjs maps the import 'WORLD3D' to
// ./world3d/index.js, or to ./world-stub.js for stub builds.
// URL flags: ?stub=1 forces the 2D world · ?fast=1 speeds up walking and animations (tests).
import { createWorld } from 'WORLD3D';
import { createStubWorld } from './world-stub.js';
import { createGame } from './game.js';

const qs = new URLSearchParams(location.search);
const flag = (k) => qs.has(k) && qs.get(k) !== '0';
const reducedMotion = matchMedia('(prefers-reduced-motion: reduce)').matches;
const sleep = (ms) => new Promise(ok => setTimeout(ok, ms));
const game = createGame({ reducedMotion });   // the stone starts waking (Python download) right away

function webglOK() {
  try {
    const c = document.createElement('canvas'), gl = c.getContext('webgl2') || c.getContext('webgl');
    if (!gl) return false;
    const lose = gl.getExtension('WEBGL_lose_context'); if (lose) lose.loseContext();   // free the probe context now
    return true;
  } catch (e) { return false; }
}
async function fontsReady() {
  if (!document.fonts || !document.fonts.load) return;
  try { await Promise.race([Promise.all([document.fonts.load('400 16px JB'), document.fonts.load('500 16px JB'), document.fonts.load('700 16px JB')]), sleep(2500)]); }
  catch (e) { /* the canvases fall back to the system monospace */ }
}
// the GLB is inlined as base64 of its gzip; DecompressionStream works in Safari 16.4+ and Chrome 80+
async function loadGLB() {
  const holder = document.getElementById('glb64');
  const b64 = holder ? holder.textContent.trim() : '';
  if (!b64 || b64.charAt(0) === '_') return null;
  if (typeof DecompressionStream !== 'function') throw new Error('this browser has no DecompressionStream');
  const bin = atob(b64), u8 = new Uint8Array(bin.length);
  for (let i = 0; i < bin.length; i++) u8[i] = bin.charCodeAt(i);
  const buf = await new Response(new Blob([u8]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
  holder.textContent = '';   // let the base64 go
  return buf;
}

(async () => {
  const container = document.getElementById('scene');
  const opts = {
    container, glb: null, fontFamily: 'JB',
    labels: game.labels(), reducedMotion, startAt: game.startAt(),
    onPick: (k) => game.onPick(k), onGround: () => game.onGround(), onExit: () => game.onExit(),
  };
  await fontsReady();
  let world = null;
  const engine = createWorld !== createStubWorld;   // false when the bundle was built with --stub / without world3d
  if (engine && !flag('stub') && webglOK()) {
    try {
      opts.glb = await loadGLB();
      if (opts.glb) world = await createWorld(opts);
    } catch (e) {
      console.warn('[decipher] the 3D view could not start; using the 2D view instead.', e);
      try { if (world && world.dispose) world.dispose(); } catch (e2) {}
      world = null; container.innerHTML = '';
    }
  }
  if (!world) { opts.glb = null; world = await createStubWorld(opts); }
  window.__world = world; window.__game = game;   // for tests and debugging
  if (flag('fast') && world.debug && world.debug.setSpeed) world.debug.setSpeed(+qs.get('fast') > 1 ? +qs.get('fast') : 6);
  game.attach(world);
  try { if (world.debug && world.debug.ready) await world.debug.ready; } catch (e) { console.warn('[decipher] world.ready', e); }
  document.body.dataset.world = world.kind === 'stub' ? 'stub' : '3d';
})().catch((e) => { console.error('[decipher] start failed', e); document.body.dataset.world = 'failed'; });
