// Decipher Tower 3D · plain 2D World.
// The no-WebGL fallback, and the harness the game logic is tested against. It implements the whole
// World interface of ../PLAN.md with ordinary DOM: one button per object (5 tablets, lamp, stone,
// door), the stone's slate, the door's plaque and a strip of open ground. "Walking" is a short delay.
// Plain on purpose: it only has to be clear and playable.

const CSS = `
.sw{position:absolute;inset:0;overflow:auto;touch-action:auto;padding:16px;background:linear-gradient(180deg,#D7E8EA 0%,#EEF4F2 100%);color:#2A2440;font:14px/1.45 -apple-system,BlinkMacSystemFont,"PingFang SC","Hiragino Sans GB","Segoe UI","Microsoft YaHei",sans-serif;-webkit-user-select:none;user-select:none;transition:padding .2s}
.sw *{box-sizing:border-box}
.sw-note{margin:0 0 14px;font-size:13px;color:#4A4560}
.sw-wall{display:grid;grid-template-columns:repeat(5,minmax(0,1fr));gap:14px 10px}
.sw-mid{display:grid;grid-template-columns:minmax(0,.8fr) minmax(0,1.7fr) minmax(0,1fr);gap:10px;margin-top:14px}
.sw-o{position:relative;display:flex;flex-direction:column;align-items:stretch;justify-content:flex-start;gap:7px;text-align:left;padding:12px 12px 14px;border:2px solid #2A2440;border-radius:12px;background:#fff;color:inherit;font:inherit;cursor:pointer;min-height:92px;transition:box-shadow .15s}
.sw-o:hover{box-shadow:0 0 0 3px #A8D5D0}
.sw-o.sel{box-shadow:0 0 0 3px #3E9898,0 0 20px rgba(62,152,152,.5)}
.sw-o.foc{outline:3px dashed #35457E;outline-offset:3px}
.sw-o:focus-visible{outline:3px solid #3E9898;outline-offset:3px}
.sw-t{font-weight:700;font-size:13px}
.sw-n{position:absolute;top:-11px;left:-9px;width:23px;height:23px;border-radius:50%;background:#2A2440;color:#F4F2EE;font:600 12px/23px "JB",monospace;text-align:center;box-shadow:0 0 0 2px #F4F2EE}
.sw-n.read{background:#1F6B70}
.sw-code{margin:0;font:500 13px/1.4 "JB",monospace;color:#57495D;white-space:pre-wrap;word-break:break-word}
.sw-scr{background:#3B3650;color:#EEF1EE;border-radius:8px;padding:8px 10px;font:500 13px/1.42 "JB",monospace;height:calc(6 * 1.42em + 16px);overflow:hidden;display:flex;flex-direction:column;justify-content:flex-end}
.sw-scr .ln{white-space:pre-wrap;word-break:break-word;min-height:1.42em}
.sw-scr .err{color:#F5AE9A}.sw-scr .dim{color:#A39DBA}
.sw-scr .cur::after{content:"\\258D";color:#A8D5D0;animation:swblink 1s steps(1) infinite}
@keyframes swblink{50%{opacity:0}}
.sw-plq{border:2px solid #B9998F;border-radius:8px;padding:6px 8px;text-align:center;font:500 13px/1.38 "JB",monospace;color:#3D3348;background:#F4F2EE}
.sw-res{font-weight:700;color:#5F5366}.sw-res.ok{color:#1F6B70}
.sw-door{background:#DCEFEC;border-color:#1F6B70}
.sw-door.open{background:#fff;border-style:dashed}
.sw-bulb{width:28px;height:28px;border-radius:50%;background:#CFC0B6;border:2px solid #2A2440;transition:background .4s,box-shadow .4s}
.sw-lamp.on .sw-bulb{background:#E3AE4C;box-shadow:0 0 18px 7px rgba(227,174,76,.6)}
.sw-s{font-size:12.5px;color:#6D6472}
.sw-ground{position:relative;margin-top:14px;min-height:62px;border:2px dashed #B3AACB;border-radius:12px;display:flex;align-items:center;gap:10px;padding:10px 40px 10px 14px;color:#6D6472;cursor:pointer}
.sw-me{position:absolute;right:10px;bottom:10px;width:16px;height:16px;border-radius:50%;background:#35457E;box-shadow:0 0 0 3px #E3AE4C;display:none}
.here>.sw-me{display:block}
.sw.walking .here>.sw-me{opacity:.45}
.dest{box-shadow:0 0 0 3px #E3AE4C}
.sw-who{font-size:12px;color:#35457E;font-weight:600}
.sw-exit{margin-left:auto;flex:none;white-space:nowrap;height:34px;padding:0 12px;border-radius:9px;border:2px solid #1F6B70;background:#fff;color:#1F6B70;font:inherit;font-weight:600;cursor:pointer}
.sw-exit[hidden]{display:none}
@media (max-width:760px),(max-aspect-ratio:1/1){
 .sw{padding:12px}
 .sw-wall{grid-template-columns:repeat(3,minmax(0,1fr))}
 .sw-mid{grid-template-columns:repeat(2,minmax(0,1fr))}
 .sw-stone{grid-column:1/-1;order:-1}
 .sw-o{min-height:80px;padding:10px 10px 12px}
 .sw-code{font-size:12px}
}
@media (prefers-reduced-motion:reduce){.sw *{transition:none!important;animation:none!important}}
`;

const esc = (s) => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

export async function createStubWorld(opts = {}) {
  const o = opts, container = o.container;
  const labels = Object.assign({ T1: 'Tablet 1', T2: 'Tablet 2', T3: 'Tablet 3', T4: 'Tablet 4', T5: 'Tablet 5', stone: 'Speaking stone', door: 'Door', lamp: 'Lamp' }, o.labels || {});
  const texts = { note: 'Simple 2D view.', here: 'you', walking: 'walking…', shut: 'shut', open: 'open', on: 'lit', off: 'dark', exit: 'Walk through the door', ground: 'Open ground' };
  const reduced = !!o.reducedMotion;
  let speed = 1, pos = o.startAt === 'door' ? 'door' : 'start', walking = false, dest = null, doorOpen = false, lampOn = false;
  let sel = null, foc = null, timer = null, typing = 0, exitRun = null, dead = false;
  const tabs = {}, plaque = { value: '?', ok: false };

  const root = document.createElement('div');
  root.className = 'sw'; root.dataset.kind = 'stub';
  const tab = (n) => `<button type="button" class="sw-o sw-tab" data-k="T${n}"><span class="sw-n">${n}</span><span class="sw-t"></span><pre class="sw-code"></pre><i class="sw-me"></i></button>`;
  root.innerHTML = `<style>${CSS}</style><p class="sw-note"></p>
    <div class="sw-wall">${[1, 2, 3, 4, 5].map(tab).join('')}</div>
    <div class="sw-mid">
      <button type="button" class="sw-o sw-lamp" data-k="lamp"><span class="sw-t"></span><span class="sw-bulb"></span><span class="sw-s"></span><i class="sw-me"></i></button>
      <button type="button" class="sw-o sw-stone" data-k="stone"><span class="sw-t"></span><div class="sw-scr"></div><i class="sw-me"></i></button>
      <button type="button" class="sw-o sw-door" data-k="door"><span class="sw-t"></span><div class="sw-plq"><div>print(door)</div><div class="sw-res">→ ?</div></div><span class="sw-s"></span><i class="sw-me"></i></button>
    </div>
    <div class="sw-ground" data-k="ground"><span class="sw-gt"></span><span class="sw-who"></span><button type="button" class="sw-exit" hidden></button><i class="sw-me"></i></div>`;
  container.append(root);
  const q = (s) => root.querySelector(s), card = (k) => root.querySelector(`[data-k="${k}"]`);
  const scr = q('.sw-scr'), ground = q('.sw-ground'), exitBtn = q('.sw-exit');

  function paint() {
    if (dead) return;
    q('.sw-note').textContent = texts.note;
    for (let n = 1; n <= 5; n++) {
      const c = card('T' + n), t = tabs[n] || {};
      c.querySelector('.sw-t').textContent = labels['T' + n] || 'Tablet ' + n;
      c.querySelector('.sw-code').textContent = t.code || '';
      c.querySelector('.sw-n').classList.toggle('read', !!t.read);
    }
    card('lamp').querySelector('.sw-t').textContent = labels.lamp;
    card('lamp').querySelector('.sw-s').textContent = lampOn ? texts.on : texts.off;
    card('lamp').classList.toggle('on', lampOn);
    card('stone').querySelector('.sw-t').textContent = labels.stone;
    card('door').querySelector('.sw-t').textContent = labels.door;
    card('door').querySelector('.sw-s').textContent = doorOpen ? texts.open : texts.shut;
    card('door').classList.toggle('open', doorOpen);
    const r = q('.sw-res'); r.textContent = '→ ' + plaque.value; r.classList.toggle('ok', !!plaque.ok);
    q('.sw-gt').textContent = texts.ground;
    exitBtn.textContent = texts.exit; exitBtn.hidden = !doorOpen || pos === 'exit';
    const at = pos === 'start' || pos === 'ground' ? 'ground' : pos === 'exit' ? 'door' : pos;
    root.querySelectorAll('[data-k]').forEach(e => {
      const k = e.dataset.k;
      e.classList.toggle('here', k === at);
      e.classList.toggle('sel', k === sel);
      e.classList.toggle('foc', k === foc);
      e.classList.toggle('dest', walking && k === (dest === 'exit' ? 'door' : dest));
    });
    root.classList.toggle('walking', walking);
    q('.sw-who').textContent = walking ? '● ' + texts.walking : '';
  }

  // "walking": a short delay; a new click re-paths at once (cancels the old walk)
  function walk(k, done) {
    if (exitRun) return;
    clearTimeout(timer); walking = true; dest = k; paint();
    timer = setTimeout(() => { walking = false; pos = k; dest = null; paint(); if (done) done(); }, Math.round(350 / speed));
  }
  const pick = (k) => walk(k, () => { if (o.onPick) o.onPick(k); });
  root.addEventListener('click', (e) => {
    if (exitRun) return;
    if (e.target.closest('.sw-exit')) { walk('exit', () => { if (o.onExit) o.onExit(); }); return; }
    const b = e.target.closest('[data-k]'), k = b && b.dataset.k;
    if (k && k !== 'ground') { pick(k); return; }
    if (o.onGround) o.onGround();
    walk('ground');
  });

  // v1's typeScreen: types the lines, keeps the last six, ends with a blinking cursor
  function line(cls, t) { const d = document.createElement('div'); d.className = 'ln ' + (cls || ''); if (t != null) d.textContent = t; return d; }
  function trim() { while (scr.children.length > 6) scr.firstChild.remove(); }
  function setStone(lines, opt = {}) {
    const ls = (lines || []).slice(-6), id = ++typing; scr.innerHTML = '';
    if (opt.instant || reduced) { ls.forEach(l => scr.append(line(l.cls, l.t))); scr.append(line('cur')); trim(); return; }
    const total = ls.reduce((a, l) => a + String(l.t).length, 0), step = Math.max(6, Math.min(32, 900 / Math.max(1, total))) / speed;
    let li = 0, ci = 0, cur = null;
    const tick = () => {
      if (id !== typing || dead) return;
      if (li >= ls.length) { scr.append(line('cur')); trim(); return; }
      const l = ls[li], t = String(l.t);
      if (!cur) { cur = line(l.cls); scr.append(cur); trim(); }
      ci++; cur.textContent = t.slice(0, ci);
      if (ci >= t.length) { li++; ci = 0; cur = null; }
      setTimeout(tick, step);
    };
    tick();
  }

  const world = {
    kind: 'stub',
    setLabels(map) { Object.assign(labels, map || {}); paint(); },
    setTexts(map) { Object.assign(texts, map || {}); paint(); },   // stub only: its own few words, in the game's language
    setTablet(n, d = {}) { tabs[n] = { code: d.code || '', read: !!d.read }; paint(); },
    setStone,
    setPlaque(d = {}) { plaque.value = d.value == null ? '?' : String(d.value); plaque.ok = !!d.ok; paint(); },
    setLamp(on) { lampOn = !!on; paint(); },
    setDoor(open) { doorOpen = !!open; paint(); },
    select(k) { sel = k || null; paint(); },
    focus(k) {
      foc = k || null; paint();
      const c = k && card(k); if (c && c.scrollIntoView) c.scrollIntoView({ block: 'nearest', behavior: reduced ? 'auto' : 'smooth' });
    },
    setInset(d = {}) { root.style.paddingRight = (16 + (d.right || 0)) + 'px'; root.style.paddingBottom = (16 + (d.bottom || 0)) + 'px'; },
    walkTo(k) { if (k && card(k)) pick(k); },
    playExit() {
      if (exitRun) return exitRun;
      clearTimeout(timer); walking = true; dest = 'exit'; paint();
      exitRun = new Promise(ok => setTimeout(() => {
        walking = false; pos = 'exit'; dest = null; exitRun = null; paint();
        try { if (o.onExit) o.onExit(); } catch (e) { console.error(e); }   // the game must ignore this one
        ok();
      }, Math.round(900 / speed)));
      return exitRun;
    },
    reset() { clearTimeout(timer); walking = false; dest = null; pos = 'start'; doorOpen = false; lampOn = false; sel = null; foc = null; paint(); root.scrollTop = 0; },
    resize() {},
    dispose() { dead = true; clearTimeout(timer); root.remove(); },
    debug: {
      screenOf(k) {
        const e = k === 'ground' ? q('.sw-gt') : card(k); if (!e) return null;
        let r = e.getBoundingClientRect();
        const box = root.getBoundingClientRect();
        if (r.top < box.top || r.bottom > box.bottom - (parseFloat(root.style.paddingBottom) || 0) + 16) { e.scrollIntoView({ block: 'center' }); r = e.getBoundingClientRect(); }
        if (!r.width || !r.height) return null;
        return { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + Math.min(r.height / 2, 40)) };
      },
      charScreen() { const e = root.querySelector('.here>.sw-me'); if (!e) return null; const r = e.getBoundingClientRect(); return { x: Math.round(r.left + r.width / 2), y: Math.round(r.top + r.height / 2) }; },
      state() { return { pos, walking, cam: foc, door: doorOpen, lamp: lampOn, sel, kind: 'stub' }; },
      teleport(k) { clearTimeout(timer); walking = false; dest = null; pos = k; paint(); },
      setSpeed(m) { speed = Math.max(0.1, +m || 1); },
      ready: Promise.resolve(),
    },
  };
  paint();
  return world;
}

// The bundler maps the import specifier 'WORLD3D' to this file when there is no 3D engine (or with --stub).
export const createWorld = createStubWorld;
