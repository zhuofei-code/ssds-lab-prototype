#!/usr/bin/env node
// Decipher Tower 3D · full playtest of floor 1 (every check of the 2D version's playtest, plus the 3D ones).
//   node test/playtest.cjs [--file ../dist/decipher-tower-3d.html] [--stub] [--prefix port-] [--shots dir] [--slow]
// Needs Playwright and its Chromium: npm install at the top of the repo, then npx playwright install chromium.
// --stub adds ?stub=1 (forces the 2D world); without it the page uses the 3D world if it can.
// Objects are clicked at world.debug.screenOf(key), through the world's own picking, so the same test
// drives the 2D stub and the 3D engine. Python loads from the jsdelivr CDN. Exit code 1 on any failure.
// 3D only: walking checks against the GLB's raw Walk / WalkLocked triangles (walkcheck.cjs):
// clicking each object walks to its Spot and frames its face beside the panel; WalkLocked is shut until the
// door opens and walkable after; every planned path stays on Walk (5 cm samples, 12 cm from walls and edges);
// the feet stay on the surface every frame; plus a touch-screen phone context (tap to walk, tap an object).
'use strict';
const path = require('path'), fs = require('fs');
const { chromium } = require('playwright');
const WC = require('./walkcheck.cjs');
const SPOT = { T1: 'Spot_T1', T2: 'Spot_T2', T3: 'Spot_T3', T4: 'Spot_T4', T5: 'Spot_T5', stone: 'Spot_Stone', door: 'Spot_Door', lamp: 'Spot_Lamp' };

const V3D = path.resolve(__dirname, '..');
const argv = process.argv.slice(2), arg = (k, d) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : d; };
const FILE = path.resolve(arg('--file', path.join(V3D, '..', 'dist', 'decipher-tower-3d.html')));
const STUB = argv.includes('--stub'), FAST = !argv.includes('--slow');
const PREFIX = arg('--prefix', 'port-'), SHOTS = path.resolve(arg('--shots', path.join(V3D, 'shots')));
const URL = 'file://' + FILE + (STUB || FAST ? '?' + [STUB && 'stub=1', FAST && 'fast=1'].filter(Boolean).join('&') : '');
const WALK_MS = +arg('--walk-timeout', 90000);

const results = [];
const check = (name, ok, detail = '') => { results.push({ name, ok: !!ok, detail }); console.log((ok ? 'PASS ' : 'FAIL ') + name + (detail ? '  · ' + String(detail).replace(/\s+/g, ' ').slice(0, 220) : '')); return !!ok; };
const sleep = (ms) => new Promise(ok => setTimeout(ok, ms));

(async () => {
  fs.mkdirSync(SHOTS, { recursive: true });
  const b = await chromium.launch({ args: ['--enable-unsafe-swiftshader', '--use-angle=swiftshader', '--ignore-gpu-blocklist'] });
  const ctx = await b.newContext({ viewport: { width: 1440, height: 900 }, locale: 'en-GB', deviceScaleFactor: 1 });
  const p = await ctx.newPage();
  const errs = [];
  p.on('pageerror', e => errs.push('pageerror ' + e.message));
  p.on('console', m => { if (m.type() === 'error') errs.push(m.text().slice(0, 300)); });
  p.on('dialog', d => d.accept());
  const shot = async (n) => { await sleep(400); await p.screenshot({ path: path.join(SHOTS, `${PREFIX}${n}.png`) }); console.log('  shot', PREFIX + n); };
  const txt = async (sel) => ((await p.innerText(sel)) || '').replace(/\s+/g, ' ').trim();   // innerText: "The stone said" / "x" keep their line break
  const ev = (fn, a) => p.evaluate(fn, a);
  const wstate = () => ev(() => window.__world.debug.state());
  const gdbg = (k) => ev((k) => window.__game.debug[k](), k);
  const dockOpen = () => ev(() => !document.getElementById('dock').hidden);
  const view = () => ev(() => document.getElementById('dock').hidden ? null : document.getElementById('panel').dataset.view);

  // ---- helpers that act through the world ----
  async function closePanel() {
    if (!(await dockOpen())) return;
    await p.click('#pClose');
    await p.waitForFunction(() => document.getElementById('dock').hidden, null, { timeout: 5000 });
  }
  async function stablePoint(key) {   // the camera may still be easing: wait until the projected point stops moving
    let last = null;
    for (let i = 0; i < 60; i++) {
      const pt = await ev((k) => window.__world.debug.screenOf(k), key);
      if (pt && last && Math.abs(pt.x - last.x) < 0.75 && Math.abs(pt.y - last.y) < 0.75) return pt;
      last = pt; await sleep(130);
    }
    return last;
  }
  async function clickWorld(key) {
    const pt = await stablePoint(key);
    if (!pt) throw new Error('screenOf(' + key + ') gave no point');
    const hit = await ev(({ x, y }) => { const e = document.elementFromPoint(x, y); if (!e) return 'nothing'; if (e.closest('#scene')) return 'scene'; return e.id ? '#' + e.id : (e.className || e.tagName); }, pt);
    if (hit === 'nothing') throw new Error(`the point for ${key} (${Math.round(pt.x)},${Math.round(pt.y)}) is off-screen; camera ${JSON.stringify((await wstate()).cam || null).slice(0, 160)}`);
    if (hit !== 'scene') throw new Error(`the point for ${key} (${Math.round(pt.x)},${Math.round(pt.y)}) is covered by ${hit}`);
    await p.mouse.click(pt.x, pt.y);
    return pt;
  }
  const waitView = (w, timeout) => p.waitForFunction((w) => !document.getElementById('dock').hidden && document.getElementById('panel').dataset.view === w && !window.__game.debug.exiting(), w, { timeout }).then(() => true, () => false);
  // Click the object where the world says it is. If that click does not open its panel (the point is
  // covered, off-screen, or does not pick the object), record a FAIL with the details and go on through
  // world.walkTo(key) (the keyboard path), so one picking problem does not hide every later check.
  async function pick(key, want = key) {
    await closePanel();
    let why = '';
    try { await clickWorld(key); if (await waitView(want, Math.min(WALK_MS, 30000))) { await sleep(250); return; } why = 'no panel after the click'; }
    catch (e) { why = e.message; }
    const s = await ev(() => { const w = window.__world.debug.state(); return { view: document.getElementById('dock').hidden ? null : document.getElementById('panel').dataset.view, exiting: window.__game.debug.exiting(), walking: w.walking, pos: w.pos, door: w.door, cam: w.cam && { mode: w.cam.mode, focus: w.cam.focus } }; });
    check(`clicking ${key} at screenOf('${key}') picks it`, false, `${why} · ${JSON.stringify(s).slice(0, 200)}`);
    await p.waitForFunction(() => !window.__game.debug.exiting(), null, { timeout: 60000 }).catch(() => {});
    await closePanel();
    await ev((k) => window.__world.walkTo(k), key);
    if (!(await waitView(want, WALK_MS))) throw new Error(`walkTo(${key}) did not open the ${want} panel either`);
    await sleep(250);
  }
  async function readTab(k, pred) {
    await pick(k);
    if (pred) await p.fill('#pred', pred);
    await p.click('#readBtn'); await p.waitForSelector('#copyBtn', { timeout: 60000 }); await sleep(500);
    return txt('#res');
  }
  async function tryCode(code) {
    await pick('stone');
    await p.fill('#ed', code);
    const before = await p.innerHTML('#res');
    await p.click('#spk');
    await p.waitForFunction((b) => { const r = document.getElementById('res'); return r && r.innerHTML !== b && !window.__game.debug.busy(); }, before, { timeout: 30000 });
    await sleep(300);
    return txt('#res');
  }

  // ---- walking data (3D): planned paths and per-frame feet positions, collected from the engine ----
  let WALK = null;                       // indexed Walk / WalkLocked triangles
  const paths = [], trace = [];
  const has3d = () => ev(() => !!(window.__world.debug && window.__world.debug.walkLog && window.__world.debug.walkTris));
  async function startWalkData() {
    if (!(await has3d())) return false;
    if (!WALK) WALK = WC.loadWalk(await ev(() => window.__world.debug.walkTris()));
    await ev(() => { window.__world.debug.walkLog(true); window.__world.debug.trace(true); });
    return true;
  }
  async function harvest() {
    if (!WALK || !(await has3d())) return;
    const d = await ev(() => ({ log: window.__world.debug.walkLog(true), tr: window.__world.debug.trace() }));
    paths.push(...d.log); for (const v of d.tr) trace.push(v);
  }
  const wpos = (n) => ev((n) => window.__world.debug.worldPos(n), n);
  const settleCam = () => p.waitForFunction(() => { const s = window.__world.debug.state(); return !s.walking && !(s.cam && s.cam.moving); }, null, { timeout: 20000 }).catch(() => {});
  // after a click-pick: the character stands on the object's Spot, and its face is framed beside the panel
  async function reachAndFrame(key) {
    const s = await wstate(), sp = await wpos(SPOT[key]);
    const d = Math.hypot(s.pos.x - sp.x, s.pos.z - sp.z), dy = Math.abs(s.pos.y - sp.y);
    check(`walk: clicking ${key} walks to ${SPOT[key]} and opens its panel`, d < 0.5 && dy < 0.15 && (await view()) === key, `d=${d.toFixed(2)} m, y=${s.pos.y.toFixed(2)} (spot ${sp.y.toFixed(2)})`);
    await settleCam(); await sleep(150);
    const fr = await ev((k) => {
      const r = window.__world.debug.faceScreenRect(k), st = document.getElementById('stage').getBoundingClientRect(), i = window.__game.debug.inset();
      return r && { r, box: { x0: st.left, y0: st.top, x1: st.right - i.right, y1: st.bottom - i.bottom } };
    }, key);
    if (fr) {
      const { r, box } = fr, inside = r.x0 >= box.x0 - 2 && r.y0 >= box.y0 - 2 && r.x1 <= box.x1 + 2 && r.y1 <= box.y1 + 2;
      check(`framing: ${key}'s face is fully visible beside the panel`, inside && r.x1 - r.x0 > 200, `face ${[r.x0, r.y0, r.x1, r.y1].map(Math.round)} free ${[box.x0, box.y0, box.x1, box.y1].map(Math.round)}`);
    }
  }

  const t0 = Date.now();
  await p.goto(URL);
  await p.waitForFunction(() => document.body.dataset.world && document.body.dataset.world !== 'loading', null, { timeout: 60000 });
  const kind = await ev(() => document.body.dataset.world);
  const bootS = (Date.now() - t0) / 1000;
  check('world started', kind === 'stub' || kind === '3d', `kind=${kind} after ${bootS.toFixed(1)} s, url=${URL.replace(/^.*\//, '')}`);
  if (kind === '3d') check('3D diorama up in under 5 s (Python excluded)', bootS < 5, bootS.toFixed(1) + ' s');
  const walk3d = kind === '3d' && await startWalkData();
  if (walk3d) {
    check('walk: Walk / WalkLocked triangles read from the GLB', WALK.walk.n > 100 && WALK.locked.n > 4, `${WALK.walk.n} + ${WALK.locked.n} triangles`);
    const ex = await wpos('Exit'), sd = await wpos('Spot_Door');
    check('gate: Exit is not walkable while the door is shut', (await ev((e) => window.__world.debug.walkable(e.x, e.y, e.z), ex)) === false);
    const pth = await ev(([a, e]) => window.__world.debug.path(a, e), [sd, ex]);
    const lastP = pth && pth[pth.length - 1];
    check('gate: no path from the door spot into the portal while the door is shut', !pth || (Math.hypot(lastP.x - ex.x, lastP.z - ex.z) > 1.5 && !WC.onLockedOnly(WALK, lastP.x, lastP.y, lastP.z)), JSON.stringify(pth));
  }
  check('starts with the intro panel', (await view()) === 'intro');
  check('intro text in English', (await txt('#panel')).includes('Words are carved into the walls'));
  check('walking hint shown in the intro', (await txt('#panel')).includes('Click the ground to walk'));
  check('stage fills the window under the bar', await ev(() => { const r = document.getElementById('stage').getBoundingClientRect(); return r.top === 52 && r.bottom === innerHeight && r.width === innerWidth; }));
  check('panel is a floating card on the right (wide)', await ev(() => { const r = document.getElementById('dock').getBoundingClientRect(); return r.right > innerWidth - 30 && r.width <= 522 && r.width >= 480 && r.top < 80 && r.bottom > innerHeight - 30; }));
  check('world inset = the card', await ev(() => { const i = window.__game.debug.inset(), r = document.getElementById('dock').getBoundingClientRect(); return Math.abs(i.right - (innerWidth - r.left)) <= 1 && i.bottom === 0; }), JSON.stringify(await gdbg('inset')));
  await shot('01-intro-waking');
  await p.waitForSelector('body[data-stone=ready]', { timeout: 180000 });
  console.log('  python ready after', ((Date.now() - t0) / 1000).toFixed(1), 's');
  check('stone slate shows "The stone is listening."', (await gdbg('stone')).some(l => l.t === 'The stone is listening.'));

  await p.click('#go');
  check('"Look around" closes the panel', !(await dockOpen()));
  check('hint pill visible in the free view', await p.isVisible('#hintPill'), await txt('#hintPill'));
  await shot('02-free');

  // ---- walking (3D): click every object from wherever the last walk ended ----
  if (walk3d) {
    // the first walk (start -> door) climbs both stairs; run it at normal speed so the per-frame trace is dense
    // (12-16 pm: 1.5 -> 1.0; the closer play view renders more pixels per frame in software GL, and at 1.5 the trace
    // came out at 98-100 frames against the 100 the check asks for)
    await ev(() => window.__world.debug.setSpeed(1.0));
    for (const k of ['door', 'lamp', 'T5', 'stone', 'T1', 'T4', 'T2', 'T3']) {
      await pick(k);
      if (k === 'door') await ev(() => window.__world.debug.setSpeed(6));
      await reachAndFrame(k);
    }
    // try to walk into the shut portal: refused, the character stays outside, no exit
    const ex = await wpos('Exit');
    await closePanel();
    const took = await ev((e) => window.__world.debug.walkToPoint(e.x, e.y, e.z), ex);
    await sleep(1500); await settleCam();
    const s = await wstate();
    check('gate: walking into the shut portal is refused', Math.hypot(s.pos.x - ex.x, s.pos.z - ex.z) > 1.5 && !WC.onLockedOnly(WALK, s.pos.x, s.pos.y, s.pos.z) && !(await gdbg('exiting')) && !s.exitFired, `walkToPoint=${took} pos=${JSON.stringify(s.pos)}`);
    await shot('02b-walked');
  }

  // ---- tablets ----
  const r1 = await readTab('T1', 'hi 42');
  check('T1 prediction "hi 42" -> Right.', /hi 42/.test(r1) && r1.includes('Right.'), r1);
  check('T1 badge read in the world', (await gdbg('state')).read.T1 === true);
  const selOf = (w) => (w.sel !== undefined ? w.sel : w.selected);   // stub: sel · engine: selected
  check('selection follows the open panel', selOf(await wstate()) === undefined || selOf(await wstate()) === 'T1', JSON.stringify(selOf(await wstate())));
  await shot('03-tablet1');
  await p.click('#nbBtn');
  const locked = await txt('.locked');
  check('notebook check page locked after one tablet', locked.includes('(1/5 tablets read, 3/5 signs seen)'), locked);
  await shot('04-notebook-locked');
  await p.click('#nbClose');
  const r2 = await readTab('T2');
  check('T2 -> "The lamp lit up."', r2.includes('The lamp lit up.'), r2);
  check('T2 -> the world lamp is lit', (await wstate()).lamp === true);
  await shot('05-tablet2-lamp');
  const r3 = await readTab('T3', 'x');
  check('T3 -> moon (prediction x is not right)', r3.includes('moon') && !r3.includes('Right.'), r3);
  const r4 = await readTab('T4');
  check('T4 -> x', /The stone said x\b/.test(r4), r4);
  await shot('06-tablet4');
  const r5 = await readTab('T5');
  check('T5 -> NameError translated', r5.includes('I don’t know the name sun. Nothing is stored under it.') && r5.includes("NameError: name 'sun' is not defined"), r5);
  check('dots: five tablets read', (await ev(() => document.querySelectorAll('#dots i.on').length)) === 5);
  await shot('07-tablet5-error');

  // ---- notebook: three tries ----
  await p.click('#nbBtn');
  check('notebook check page unlocked', await p.isVisible('.pics'));
  await p.fill('input[data-g=print]', 'makes the stone say it');
  const placeAll = async (order) => { for (let i = 0; i < 5; i++) { await p.click(`.chip[data-g=${order[i]}]`); await p.click(`.pic[data-i="${i}"]`); } };
  await placeAll(['print', 'name', 'number', 'assign', 'quote']); await p.click('#chk');
  check('notebook try 1 -> "Not quite."', (await txt('#verdict')) === 'Not quite.', await txt('#verdict'));
  await p.click('.pic[data-i="0"]'); await p.click('.pic[data-i="1"]');
  await p.click('.chip[data-g=print]'); await p.click('.pic[data-i="0"]'); await p.click('.chip[data-g=name]'); await p.click('.pic[data-i="1"]');
  await p.click('#chk');
  check('notebook try 2 -> "Not quite. 3 of 5 are right."', (await txt('#verdict')) === 'Not quite. 3 of 5 are right.', await txt('#verdict'));
  await shot('08-notebook-wrong');
  await p.click('.pic[data-i="0"]'); await p.click('.pic[data-i="1"]');
  await p.click('.chip[data-g=name]'); await p.click('.pic[data-i="0"]'); await p.click('.chip[data-g=print]'); await p.click('.pic[data-i="1"]');
  await p.click('#chk');
  check('notebook try 3 -> confirmed', (await p.isVisible('.stamp')) && (await gdbg('state')).confirmed === true);
  check('guess saved', (await gdbg('state')).guess.print === 'makes the stone say it');
  await shot('09-notebook-confirmed');
  await p.click('#nbClose');

  // ---- the door, then the stone ----
  await pick('door');
  const dtx = await txt('#panel');
  check('door panel: wants sun, hears nothing', dtx.includes('It opens when it hears: sun') && dtx.includes('Right now it hears: nothing. It does not know the name door.'), dtx);
  check('plaque shows print(door) -> ?', JSON.stringify(await gdbg('plaque')) === JSON.stringify({ value: '?', ok: false }), JSON.stringify(await gdbg('plaque')));
  await shot('10-door');
  const A = await tryCode('door = sun');
  check('stone: door = sun -> NameError translated', A.includes('I don’t know the name sun.') && A.includes('The door read print(door), but it does not know the name door.'), A);
  await shot('11-stone-nameerror');
  const B = await tryCode('print("hi)');
  check('stone: print("hi) -> quote never closes', B.includes('A quote mark opens but never closes.'), B);
  const C = await tryCode('door = “sun”');
  check('stone: curly quotes -> unknown character', C.includes('There is a character Python does not know'), C);
  const D = await tryCode('print("sun")');
  check('stone: print("sun") -> says sun, door shut', D.includes('The stone said sun') && D.includes('does not know the name door') && (await wstate()).door === false, D);
  const E = await tryCode('door = "Sun"');
  check('stone: door = "Sun" -> heard Sun, not sun', E.includes('The door heard Sun, not sun.') && (await wstate()).door === false, E);
  check('plaque shows Sun (not ok)', JSON.stringify(await gdbg('plaque')) === JSON.stringify({ value: 'Sun', ok: false }));
  check('jars show door "Sun"', (await txt('#jars')).replace(/\s/g, '').includes('door"Sun"'), await txt('#jars'));

  // while True: pass -> stopped after about 6 s, the stone wakes again and keeps the message
  await pick('stone');
  await p.fill('#ed', 'while True:\n    pass');
  const tl = Date.now();
  await p.click('#spk');
  await p.waitForSelector('body[data-stone=waking]', { timeout: 20000 });
  const stopped = (Date.now() - tl) / 1000;
  check('while True: pass stopped after about 6 s', stopped > 5 && stopped < 9.5, stopped.toFixed(1) + ' s');
  await p.waitForSelector('body[data-stone=ready]', { timeout: 180000 }); await sleep(400);
  const F = await txt('#res');
  check('after the restart the panel keeps the "too long" message', F.includes('The stone stopped: this code ran too long'), F);
  check('after the restart the slate keeps "Stopped: it ran too long."', (await gdbg('stone')).some(l => l.t === 'Stopped: it ran too long.' && l.cls === 'err'), JSON.stringify(await gdbg('stone')));
  check('after the restart the jars are empty', (await txt('#jars')).includes('none yet'));
  await shot('12-after-loop');

  // door = "sun" -> door opens -> toast -> playExit -> done card
  const G = await tryCode('door = "sun"');
  check('stone: door = "sun" -> the door opened', G.includes('The door heard sun and opened.'), G);
  check('world door open', (await wstate()).door === true);
  check('plaque shows sun (ok)', JSON.stringify(await gdbg('plaque')) === JSON.stringify({ value: 'sun', ok: true }));
  await p.waitForFunction(() => document.getElementById('toast').classList.contains('on') && document.getElementById('toast').textContent.includes('The door is open.'), null, { timeout: 8000 }).then(() => check('toast "The door is open."', true), () => check('toast "The door is open."', false));
  await shot('13-door-open');
  await p.waitForFunction(() => window.__game.debug.exiting(), null, { timeout: 10000 }).then(() => check('exit walk starts (panel closed)', true), () => check('exit walk starts (panel closed)', false));
  check('panel closed during the exit walk', !(await dockOpen()));
  await p.waitForFunction(() => !document.getElementById('dock').hidden && document.getElementById('panel').dataset.view === 'done', null, { timeout: 60000 });
  const done = await txt('#panel');
  check('done card after playExit', done.includes('Floor 1 cleared') && done.includes('The door heard sun.'), done);
  check('done card: floor-2 teaser', done.includes('Floor 2 is on the terrace above.'), done);
  check('done card: glossary of five', (await ev(() => document.querySelectorAll('.gloss code').length)) === 5 && done.includes('What you deciphered'));
  check('done card shown once (onExit from the walk ignored)', !(await gdbg('exiting')));
  if (walk3d) {
    const ex = await wpos('Exit'), s = await wstate();
    check('gate: Exit is walkable once the door is open', (await ev((e) => window.__world.debug.walkable(e.x, e.y, e.z), ex)) === true);
    check('gate: the exit walk went through the portal to Exit (on WalkLocked)', Math.hypot(s.pos.x - ex.x, s.pos.z - ex.z) < 1.0 && Math.abs(s.pos.y - ex.y) < 0.15 && WC.onLockedOnly(WALK, s.pos.x, s.pos.y, s.pos.z), JSON.stringify(s.pos));
  }
  await shot('14-done');

  // (the Chinese-language checks are gone: the game is English only now)
  check('no language button', (await p.$('#langBtn')) === null);
  check('page language is English', (await ev(() => document.documentElement.lang)) === 'en');

  // ---- keyboard: hidden object buttons, Enter walks there, Esc closes ----
  await closePanel();
  await p.focus('#objs [data-k="lamp"]');
  const ks = await wstate();
  check('keyboard: focus selects the lamp', selOf(ks) === undefined || selOf(ks) === 'lamp', JSON.stringify(selOf(ks)));
  check('keyboard: focused object button is visible', await ev(() => { const r = document.querySelector('#objs [data-k="lamp"]').getBoundingClientRect(); return r.width > 40 && r.height > 20; }));
  await p.keyboard.press('Enter');
  await p.waitForFunction(() => !document.getElementById('dock').hidden && document.getElementById('panel').dataset.view === 'lamp', null, { timeout: WALK_MS }).then(() => check('keyboard: Enter walks to the lamp and opens it', true), () => check('keyboard: Enter walks to the lamp and opens it', false));
  // the while-True restart made the stone forget lamp = "on", so the lamp went out (as in the 2D version)
  await p.keyboard.press('Escape');
  check('keyboard: Esc closes the panel', !(await dockOpen()));
  check('keyboard: focus returns to the lamp button', await ev(() => document.activeElement && document.activeElement.dataset.k === 'lamp'));
  // clicking open ground closes the panel (when the world can give a ground point)
  await pick('door');
  const gpt = await ev(() => window.__world.debug.screenOf('ground'));
  if (gpt) { await clickWorld('ground'); await sleep(600); check('clicking the ground closes the panel', !(await dockOpen())); }
  else console.log('  (skip) the world gives no ground point');

  // ---- reload keeps progress ----
  await harvest();
  await p.reload();
  await p.waitForFunction(() => document.body.dataset.world && document.body.dataset.world !== 'loading', null, { timeout: 60000 });
  if (walk3d) await startWalkData();
  await sleep(500);
  const s2 = await gdbg('state');
  check('reload: progress kept', s2.doorOpen && s2.confirmed && Object.keys(s2.read).length === 5 && s2.intro, JSON.stringify(s2).slice(0, 200));
  check('reload: language kept (English)', (await gdbg('lang')) === 'en');
  check('reload: world starts at the door, open', (await wstate()).door === true && (await ev(() => window.__game.startAt())) === 'door' && (kind !== 'stub' || (await wstate()).pos === 'door'), JSON.stringify(await wstate()));
  check('reload: hint card with progress', (await view()) === 'hint' && (await txt('#panel')).includes('5/5'), await txt('#panel'));
  check('reload: dots', (await ev(() => document.querySelectorAll('#dots i.on').length)) === 5);
  check('reload: save key is ssds.decipher3d.floor1', await ev(() => !!localStorage.getItem('ssds.decipher3d.floor1')));
  await shot('19-reload');
  await p.waitForSelector('body[data-stone=ready]', { timeout: 180000 });
  await pick('door');
  check('reload: door panel says open', (await txt('#panel')).includes('The door is open.'));
  await p.click('#seeDone');
  check('reload: done card reachable from the door', (await view()) === 'done' && (await txt('#panel')).includes('Floor 1 cleared'));

  // ---- 390 x 844 ----
  await p.setViewportSize({ width: 390, height: 844 }); await sleep(700);
  const sheet = await ev(() => { const r = document.getElementById('dock').getBoundingClientRect(); return { w: r.width, b: r.bottom, h: r.height, t: r.top }; });
  check('mobile: bottom sheet', sheet.w === 390 && Math.abs(sheet.b - 844) < 1 && sheet.h <= 844 * 0.56, JSON.stringify(sheet));
  check('mobile: world inset = sheet height', await ev(() => { const i = window.__game.debug.inset(), r = document.getElementById('dock').getBoundingClientRect(); return i.right === 0 && Math.abs(i.bottom - (innerHeight - r.top)) <= 1; }), JSON.stringify(await gdbg('inset')));
  check('mobile: header fits', await ev(() => { const t = document.querySelector('.tools').getBoundingClientRect(); return t.right <= innerWidth; }));
  await shot('20-mobile-done');
  await pick('stone');
  check('mobile: stone sheet', (await view()) === 'stone');
  await p.fill('#ed', 'print("hi")'); await p.click('#spk'); await sleep(1500);
  check('mobile: the stone answers', (await txt('#res')).includes('hi'));
  await shot('21-mobile-stone');
  await closePanel();
  await shot('22-mobile-free');
  await p.click('#nbBtn'); await sleep(300);
  await shot('23-mobile-notebook');
  await p.click('#nbClose');
  await p.setViewportSize({ width: 1440, height: 900 }); await sleep(500);

  // ---- ↺ resets progress and the world ----
  await p.click('#resetBtn'); await sleep(800);
  const s3 = await gdbg('state'), w3 = await wstate();
  check('reset: progress cleared', !s3.doorOpen && !s3.confirmed && Object.keys(s3.read).length === 0 && !s3.intro, JSON.stringify(s3).slice(0, 160));
  check('reset: world door shut, lamp off', w3.door === false && w3.lamp === false, JSON.stringify(w3));
  check('reset: character back at the start', kind !== 'stub' || w3.pos === 'start', JSON.stringify(w3));
  check('reset: intro panel', (await view()) === 'intro');
  check('reset: dots cleared', (await ev(() => document.querySelectorAll('#dots i.on').length)) === 0);
  check('reset: slate and plaque reset', JSON.stringify(await gdbg('plaque')) === JSON.stringify({ value: '?', ok: false }) && (await gdbg('stone')).some(l => l.t === 'The stone is listening.'));
  if (walk3d) {
    const ex = await wpos('Exit');
    check('reset: WalkLocked is shut again', (await ev((e) => window.__world.debug.walkable(e.x, e.y, e.z), ex)) === false);
  }
  await shot('24-reset');

  // ---- walking (3D): every planned path and every traced frame against the GLB's walk triangles ----
  if (walk3d) {
    await harvest();
    let samples = 0; const offWalk = [], lockedP = [];
    for (const e of paths) {
      const r = WC.checkPath(e.pts, e.door, WALK); samples += r.samples;
      for (const pr of r.problems) (/WalkLocked/.test(pr) ? lockedP : offWalk).push(pr);
    }
    check(`walk: all ${paths.length} planned paths stay on the walk surface, 12 cm clear of walls and edges`, paths.length >= 10 && offWalk.length === 0, `${samples} samples every 5 cm · ${offWalk.slice(0, 3).join(' | ')}`);
    check('walk: no planned path enters WalkLocked while the door is shut', lockedP.length === 0, lockedP.slice(0, 3).join(' | '));
    const t = WC.checkTrace(trace, WALK);
    const lockedT = t.problems.filter(x => /WalkLocked/.test(x)), otherT = t.problems.filter(x => !/WalkLocked/.test(x));
    check('walk: the feet stay on the walk surface in every rendered frame (no floating or sinking)', t.samples >= 100 && otherT.length === 0, `${t.samples} frames, worst ${t.maxErr.toFixed(3)} m · ${otherT.slice(0, 3).join(' | ')}`);
    check('walk: never standing on WalkLocked while the door is shut', lockedT.length === 0, lockedT.slice(0, 3).join(' | '));
  }

  // ---- a touch phone (390 x 844, hasTouch): tap the ground to walk, tap an object to open it ----
  {
    const tctx = await b.newContext({ viewport: { width: 390, height: 844 }, locale: 'en-GB', deviceScaleFactor: 1, hasTouch: true, isMobile: true });
    const tp = await tctx.newPage();
    tp.on('pageerror', e => errs.push('touch pageerror ' + e.message));
    tp.on('console', m => { if (m.type() === 'error') errs.push('touch ' + m.text().slice(0, 300)); });
    await tp.goto(URL);
    await tp.waitForFunction(() => document.body.dataset.world && document.body.dataset.world !== 'loading', null, { timeout: 60000 });
    check('touch: walking hint says Tap', (await tp.innerText('#panel')).includes('Tap the ground to walk'), (await tp.innerText('#panel')).slice(0, 120));
    await tp.tap('#go'); await sleep(600);
    const tstate = () => tp.evaluate(() => window.__world.debug.state());
    const point = async (k) => { for (let i = 0; i < 40; i++) { const q = await tp.evaluate((k) => window.__world.debug.screenOf(k), k); if (q) return q; await sleep(150); } return null; };
    if (kind === '3d') {
      const before = (await tstate()).pos, g = await point('ground');
      if (g) {
        await tp.touchscreen.tap(g.x, g.y);
        await tp.waitForFunction(() => !window.__world.debug.state().walking, null, { timeout: 30000 }).catch(() => {});
        await sleep(400);
        const after = (await tstate()).pos;
        check('touch: tapping the ground walks there', Math.hypot(after.x - before.x, after.z - before.z) > 0.8, `${JSON.stringify(before)} -> ${JSON.stringify(after)}`);
      } else check('touch: tapping the ground walks there', false, 'no ground point');
    }
    const sp = await point('stone');
    if (sp) await tp.touchscreen.tap(sp.x, sp.y);
    const opened = await tp.waitForFunction(() => !document.getElementById('dock').hidden && document.getElementById('panel').dataset.view === 'stone', null, { timeout: WALK_MS }).then(() => true, () => false);
    check('touch: tapping the stone walks there and opens the stone sheet', opened, sp ? JSON.stringify(sp) : 'no point');
    await sleep(400); await tp.screenshot({ path: path.join(SHOTS, `${PREFIX}25-touch-stone.png`) }); console.log('  shot', PREFIX + '25-touch-stone');
    await tctx.close();
  }

  check('no console errors', errs.length === 0, JSON.stringify(errs));
  await b.close();
  const bad = results.filter(r => !r.ok);
  console.log(`\n${results.length - bad.length}/${results.length} checks passed in ${((Date.now() - t0) / 1000).toFixed(0)} s` + (bad.length ? '\nFAILED: ' + bad.map(r => r.name).join(' | ') : ''));
  process.exit(bad.length ? 1 : 0);
})().catch(async (e) => { console.error('FATAL', e && e.stack || e); process.exit(2); });
