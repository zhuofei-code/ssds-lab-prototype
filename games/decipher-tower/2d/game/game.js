(() => {
'use strict';
// ---------- level data ----------
const HOT = __HOT__;
const IMG = { '00': '__IMG_00__', '10': '__IMG_10__', '01': '__IMG_01__', '11': '__IMG_11__' };
const PY = 'https://cdn.jsdelivr.net/pyodide/v0.27.7/full/';
const TABS = [
  { id: 'T1', code: 'print("hi")\nprint(42)' },
  { id: 'T2', code: 'lamp = "on"' },
  { id: 'T3', code: 'x = "moon"\nprint(x)' },
  { id: 'T4', code: 'x = "moon"\nprint("x")' },
  { id: 'T5', code: 'print(sun)' },
];
const GL = ['print', 'quote', 'assign', 'name', 'number'];
const GSHOW = { print: 'print( )', quote: '" "', assign: '=', name: 'x', number: '42' };
const PICS = ['name', 'print', 'number', 'assign', 'quote'];   // order of pictures on the check page
const DOOR_WORD = 'sun';
const KEY = 'ssds.decipher.floor1';

const S = {
en: {
  title: 'Decipher Tower', floor: 'Floor 1 · Words on the wall', notebook: 'Notebook',
  reset_q: 'Start floor 1 again? Your notebook will be cleared.',
  intro_h: 'Floor 1 · Words on the wall',
  intro: 'Words are carved into the walls of this hall. Click a tablet to read it to the <b>speaking stone</b> in the middle, then watch what the stone says and what changes in the room. Write your guesses in the <b>notebook</b>. The door on the right is waiting to hear a word.',
  start: 'Look around',
  hint_h: 'In the hall', hint: 'Click a tablet, the stone, the lamp or the door.',
  st_tabs: 'Tablets read', st_signs: 'Signs in the notebook', st_check: 'Notebook check page', st_door: 'Door',
  st_locked: 'not yet', st_open: 'ready to check', st_done: 'confirmed', door_shut: 'shut', door_opened: 'open',
  tablet: 'Tablet', read_btn: 'Read it to the stone', predict_ph: 'Optional: what will the stone say?',
  tablet_hint: 'After reading it, compare it with the other tablets. What is the same? What is different?',
  stone_said: 'The stone said', then: 'Then', stone_silent: 'The stone said nothing.', you_predicted: 'You predicted', pred_ok: 'Right.',
  lamp_on: 'The lamp lit up.', lamp_off: 'The lamp went out.',
  copy_btn: 'Copy to the stone and change it',
  stone_h: 'The speaking stone', stone_ph: 'Write Python here', speak_btn: 'Speak', forget_btn: 'Forget everything', forgot: 'The stone forgot every name.',
  stone_hint: 'Write a line or two and press Speak. The stone keeps every name you store until you press Forget everything.',
  remembers: 'Names the stone remembers', none_yet: 'none yet',
  waking: 'The stone is waking up…', ready: 'The stone is listening.',
  wake_fail: 'The stone could not wake up. The first time, it needs the internet to load Python (about 10 MB).', wake_fail_short: 'No Python. Check the internet.', retry: 'Try again',
  too_long: 'The stone stopped: this code ran too long and may never end. The stone had to start again, so it forgot every name.', too_long_short: 'Stopped: it ran too long.',
  door_h: 'The door', door_txt: 'The plaque above the door carves the door’s own line of code. Every time the stone finishes speaking, the door reads this line too.',
  door_wants: 'It opens when it hears', door_now: 'Right now it hears: {v}', door_nothing: 'nothing. It does not know the name door.',
  door_is_open: 'The door is open.', door_go: 'Write on the stone',
  door_unknown: 'The door read print(door), but it does not know the name door.', door_heard: 'The door heard {v}, not sun.', door_open: 'The door heard sun and opened.',
  lamp_h: 'The lamp', lamp_txt: 'An old lamp hangs above tablet 2. It seems to be listening for its name.', lamp_is_on: 'It is lit.', lamp_is_off: 'It is dark.',
  nb_glyphs: 'Signs', nb_glyphs_sub: 'Every sign you have seen on a tablet. Write what you think it means.',
  guess_ph: 'Your guess…', unseen: 'not seen yet', name_sub: 'a word without quotes, such as x or lamp',
  nb_verify: 'Check page', nb_locked: 'This page appears once you have seen all five signs and read at least four tablets.<br>({n}/5 tablets read, {g}/5 signs seen)',
  nb_instr: 'Put each sign on the picture that shows what it does. Click a sign, then click a picture.', nb_done: 'Every sign is confirmed.',
  check: 'Check', not_yet: 'Not quite.', n_right: 'Not quite. {n} of 5 are right.', confirmed: 'Confirmed. The meanings are now in your notebook.', stamp: 'confirmed',
  nb_unlocked: 'A new page has appeared in your notebook.', new_signs: 'New in your notebook:',
  m_print: '<b>print( )</b> shows what is inside the brackets on the stone. Python calls this <b>output</b>.',
  m_quote: 'Quote marks hold <b>text</b>, kept exactly as written. Python calls it a <b>string</b>.',
  m_assign: '<b>=</b> stores the value on its right under the name on its left. Python calls it <b>assignment</b>.',
  m_name: 'A word without quotes is a <b>name</b>. It stands for whatever is stored under it. Python calls it a <b>variable</b>.',
  m_number: 'Numbers are written as they are, without quotes. Python calls <b>42</b> an <b>integer</b>.',
  cap_print: 'the stone shows it', cap_quote: 'text, exactly as written', cap_assign: 'put it into a named jar', cap_name: 'the label on a jar', cap_number: 'a count',
  done_h: 'Floor 1 cleared', done_txt: 'The door heard sun. You can now read and write print( ), text in quotes, numbers, names and =.',
  next_floor: 'Floor 2 (comparing things: True and False) is still being carved.', done_nb: 'Your notebook still has a page to check.',
  open_nb: 'Open the notebook', stay: 'Stay in the hall', gloss_h: 'What you deciphered',
  g_print: 'output', g_quote: 'string (text)', g_assign: 'assignment', g_name: 'variable', g_number: 'integer',
  python_says: 'Python says', line: 'line {n}', door_opened_toast: 'The door is open.',
  err_name: 'I don’t know the name {name}. Nothing is stored under it.',
  err_quote: 'A quote mark opens but never closes.',
  err_open: 'A bracket ( opens but never closes.',
  err_close: 'There is a ) with no ( before it.',
  err_printparen: 'print needs brackets: print(...)',
  err_left: 'The left side of = must be a name, not text in quotes or a number.',
  err_indent: 'This line starts with extra spaces.',
  err_char: 'There is a character Python does not know, often a curly quote “ ” or a full-width bracket. Use straight quotes " " and plain brackets ( ).',
  err_comma: 'Two things sit side by side with nothing joining them.',
  err_syntax: 'I can’t read this line. Something is out of place.',
  err_type: 'Each word is fine, but these things don’t fit together.',
  err_other: 'Something went wrong while reading.',
},
};

// ---------- pictures for the check page (original drawings) ----------
const INK = '#2A2440';
const SW = `stroke="${INK}" stroke-width="2.6" stroke-linejoin="round" stroke-linecap="round"`;
const JAR = (x) => `<path d="M${x + 6} 46h40v6c10 4 14 11 14 20v24a8 8 0 0 1-8 8H${x}a8 8 0 0 1-8-8V72c0-9 4-16 14-20z" fill="#A8D5D0"/><rect x="${x + 2}" y="40" width="48" height="8" rx="3" fill="#3E9898"/>`;
const SVG = {
  print: `<svg viewBox="0 0 160 112" aria-hidden="true"><g ${SW}><path d="M22 105h116" fill="none"/><rect x="32" y="57" width="96" height="48" rx="6" fill="#E7DDD6"/><rect x="42" y="65" width="76" height="32" rx="3" fill="#3B3650"/><path d="M64 9h66a8 8 0 0 1 8 8v16a8 8 0 0 1-8 8H100l-14 12V41H64a8 8 0 0 1-8-8V17a8 8 0 0 1 8-8z" fill="#fff"/></g><rect x="50" y="73" width="38" height="5" rx="2.5" fill="#EEF1EE"/><rect x="50" y="84" width="24" height="5" rx="2.5" fill="#A8D5D0"/><text x="97" y="30.5" text-anchor="middle" font-family="JB,monospace" font-size="15" font-weight="500" fill="${INK}">hello</text></svg>`,
  quote: `<svg viewBox="0 0 160 112" aria-hidden="true"><g ${SW}><path d="M28 30l100-9 6 62-100 9z" fill="#fff"/><path d="M46 75l74-6.6" fill="none" stroke-dasharray="1 7"/></g><text x="81" y="63" transform="rotate(-5 81 56)" text-anchor="middle" font-family="JB,monospace" font-size="25" font-weight="600" fill="${INK}">moon</text></svg>`,
  assign: `<svg viewBox="0 0 160 112" aria-hidden="true"><g ${SW}>${JAR(66)}<rect x="74" y="76" width="36" height="16" rx="2" fill="#fff"/><rect x="10" y="12" width="40" height="20" rx="2" fill="#fff" transform="rotate(-8 30 22)"/><path d="M52 19c24-11 42-3 41 17" fill="none"/><path d="M86 29l7 9 7-9" fill="none"/></g><rect x="18" y="19" width="22" height="4" rx="2" fill="${INK}" transform="rotate(-8 30 22)"/></svg>`,
  name: `<svg viewBox="0 0 160 112" aria-hidden="true"><g ${SW}>${JAR(36)}<rect x="46" y="76" width="32" height="16" rx="2" fill="#fff"/><path d="M86 45q16 2 22 17" fill="none"/><path d="M108 52h36a4 4 0 0 1 4 4v18a4 4 0 0 1-4 4h-36l-10-13z" fill="#E3AE4C"/><circle cx="108" cy="65" r="2.4" fill="${INK}"/></g><rect x="52" y="82" width="20" height="4" rx="2" fill="${INK}"/><text x="129" y="73" text-anchor="middle" font-family="JB,monospace" font-size="20" font-weight="700" fill="${INK}">x</text></svg>`,
  number: `<svg viewBox="0 0 160 112" aria-hidden="true"><g ${SW}><ellipse cx="38" cy="83" rx="17" ry="12" fill="#CFC0B6"/><ellipse cx="73" cy="88" rx="15" ry="11" fill="#B9998F"/><ellipse cx="56" cy="61" rx="14" ry="10" fill="#E7DDD6"/><path d="M96 74h22M111 67l8 7-8 7" fill="none"/></g><text x="138" y="88" text-anchor="middle" font-family="JB,monospace" font-size="38" font-weight="600" fill="${INK}">3</text></svg>`,
};

// ---------- Python on the speaking stone (Pyodide, in a worker with a time limit) ----------
const PY_SETUP = `
import sys, io, json, traceback
_ns = {'__name__': '__main__'}
def _snap():
    out = {}
    for k, v in list(_ns.items()):
        if k.startswith('__'):
            continue
        if v is None or isinstance(v, (bool, int, float, str)):
            r = repr(v)
        else:
            r = '<' + type(v).__name__ + '>'
        out[k] = r if len(r) <= 40 else r[:39] + '…'
    return out
def _exec(code):
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    err = None
    try:
        exec(compile(code, '<stone>', 'exec'), _ns)
    except SyntaxError as e:
        err = {'type': type(e).__name__, 'msg': str(e.msg), 'line': e.lineno}
    except BaseException as e:
        line = None
        for fr in traceback.extract_tb(e.__traceback__):
            if fr.filename == '<stone>':
                line = fr.lineno
        err = {'type': type(e).__name__, 'msg': str(e), 'line': line}
    finally:
        sys.stdout = old
    s = buf.getvalue()
    if len(s) > 3000:
        s = s[:3000] + '\\n…'
    return {'out': s, 'err': err}
def _turn(code):
    main = _exec(code)
    door = _exec('print(door)')
    return json.dumps({'main': main, 'door': door, 'vars': _snap()})
def _reset():
    _ns.clear()
    _ns['__name__'] = '__main__'
    return json.dumps({'vars': {}})
`;
const WSRC = `let py=null;
self.onmessage=async(e)=>{const d=e.data;
 if(d.op==='boot'){try{importScripts(d.url+'pyodide.js');py=await loadPyodide({indexURL:d.url});py.runPython(d.setup);postMessage({op:'ready'});}catch(err){postMessage({op:'fatal',msg:String(err&&err.message||err)});}return;}
 try{const f=py.globals.get(d.op==='reset'?'_reset':'_turn');const r=d.op==='reset'?f():f(d.code);if(f.destroy)f.destroy();postMessage({id:d.id,res:r});}
 catch(err){postMessage({id:d.id,res:JSON.stringify({main:{out:'',err:{type:'StoneError',msg:String(err&&err.message||err)}},door:{out:'',err:{type:'NameError',msg:''}},vars:{}})});}
};`;

const Stone = {
  st: 'off', w: null, q: new Map(), n: 0, mode: 'worker', py: null,
  set(s) { this.st = s; document.body.dataset.stone = s; idleScreen(); if (view.fn === showStone) showStone(); },
  start() {
    this.set('waking');
    let url;
    try { url = URL.createObjectURL(new Blob([WSRC], { type: 'text/javascript' })); this.w = new Worker(url); }
    catch (e) { this.startMain(); return; }
    this.w.onmessage = (e) => {
      const d = e.data;
      if (d.op === 'ready') { this.set('ready'); return; }
      if (d.op === 'fatal') { this.set('failed'); return; }
      const p = this.q.get(d.id);
      if (p) { clearTimeout(p.t); this.q.delete(d.id); p.ok(JSON.parse(d.res)); }
    };
    this.w.onerror = () => { if (this.st === 'waking') { try { this.w.terminate(); } catch (e) {} this.startMain(); } };
    this.w.postMessage({ op: 'boot', url: PY, setup: PY_SETUP });
  },
  async startMain() {
    this.mode = 'main';
    try {
      if (!window.loadPyodide) await new Promise((ok, no) => { const s = document.createElement('script'); s.src = PY + 'pyodide.js'; s.onload = ok; s.onerror = no; document.head.append(s); });
      this.py = await window.loadPyodide({ indexURL: PY }); this.py.runPython(PY_SETUP); this.set('ready');
    } catch (e) { this.set('failed'); }
  },
  call(op, code) {
    if (this.mode === 'main') {
      const f = this.py.globals.get(op === 'reset' ? '_reset' : '_turn');
      return Promise.resolve(JSON.parse(op === 'reset' ? f() : f(code)));
    }
    return new Promise((ok, no) => {
      const id = ++this.n;
      const t = setTimeout(() => { this.q.delete(id); this.restart(); no('timeout'); }, 6000);
      this.q.set(id, { ok, t });
      this.w.postMessage({ op, code, id });
    });
  },
  restart() {
    try { this.w.terminate(); } catch (e) {}
    this.q.forEach(p => clearTimeout(p.t)); this.q.clear();
    world.vars = {}; world.lamp = false; world.door = null; setBg(); renderPlaque();
    this.start();
  },
};

// ---------- state ----------
const fresh = () => ({ read: {}, seen: {}, guess: {}, placed: {}, tries: 0, confirmed: false, doorOpen: false, doorSeen: false, intro: false, nbNew: false, unlockedSeen: false });
let st = (() => { try { return Object.assign(fresh(), JSON.parse(localStorage.getItem(KEY) || '{}')); } catch (e) { return fresh(); } })();
const save = () => { try { localStorage.setItem(KEY, JSON.stringify(st)); } catch (e) {} };
const lang = 'en';   // the game is in English only
const world = { vars: {}, lamp: false, door: null, draft: null, lines: null, stoneRes: null, tabRes: {} };
let view = { fn: null, args: [] }, busy = false, selChip = null;
const isMac = /Mac|iPhone|iPad/.test(navigator.platform || navigator.userAgent);

// ---------- helpers ----------
const $ = (s, r = document) => r.querySelector(s);
const esc = (s) => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
function L(k, v) { let s = S[lang][k] ?? S.en[k] ?? k; if (v) for (const x in v) s = s.split('{' + x + '}').join(v[x]); return s; }
function el(tag, attrs = {}, html) {
  const e = document.createElement(tag);
  for (const k in attrs) { if (k === 'class') e.className = attrs[k]; else if (k.startsWith('on')) e.addEventListener(k.slice(2), attrs[k]); else e.setAttribute(k, attrs[k]); }
  if (html != null) e.innerHTML = html; return e;
}
function rect(k) {
  const p = HOT[k], xs = p.map(q => q[0]), ys = p.map(q => q[1]);
  const x0 = Math.min(...xs), x1 = Math.max(...xs), y0 = Math.min(...ys), y1 = Math.max(...ys);
  return { x: x0, y: y0, w: x1 - x0, h: y1 - y0 };
}
function place(e, r, pad = [0, 0, 0, 0]) {
  e.style.left = (r.x - pad[0]) * 100 + '%'; e.style.top = (r.y - pad[1]) * 100 + '%';
  e.style.width = (r.w + pad[0] + pad[2]) * 100 + '%'; e.style.height = (r.h + pad[1] + pad[3]) * 100 + '%';
}
function hl(code) {
  let o = '', m;
  const re = /("[^"\n]*"?|'[^'\n]*'?)|(\d+(?:\.\d+)?)|([A-Za-z_]\w*)|(==|=)|([()])|([^"'\dA-Za-z_=()]+)/g;
  while ((m = re.exec(code))) {
    if (m[1]) o += `<span class="t-str">${esc(m[1])}</span>`;
    else if (m[2]) o += `<span class="t-num">${m[2]}</span>`;
    else if (m[3]) o += m[3] === 'print' ? '<span class="t-fn">print</span>' : `<span class="t-name">${esc(m[3])}</span>`;
    else if (m[4]) o += `<span class="t-eq">${m[4]}</span>`;
    else if (m[5]) o += `<span class="t-par">${m[5]}</span>`;
    else o += esc(m[6]);
  }
  return o;
}
const KW = new Set('print True False None and or not if else elif for while in is def return import from as class with try except finally pass break continue lambda global nonlocal del yield raise assert async await'.split(' '));
function glyphsIn(code) {
  const s = code.replace(/"[^"\n]*"?|'[^'\n]*'?/g, '""'), o = new Set();
  if (/\bprint\s*\(/.test(s)) o.add('print');
  if (/["']/.test(code)) o.add('quote');
  if (/(^|[^=!<>+\-*/%])=(?!=)/m.test(s)) o.add('assign');
  if ((s.match(/[A-Za-z_]\w*/g) || []).some(w => !KW.has(w))) o.add('name');
  if (/(^|[^\w.])\d/m.test(s)) o.add('number');
  return o;
}
function explain(e) {
  const m = e.msg || ''; let k = 'err_other', v, mm;
  if (e.type === 'NameError' && (mm = m.match(/name '(.+?)' is not defined/))) { k = 'err_name'; v = { name: mm[1] }; }
  else if (/SyntaxError|IndentationError|TabError/.test(e.type)) {
    if (/invalid character|non-printable|invalid non/.test(m)) k = 'err_char';
    else if (/unterminated string|EOL while scanning|unterminated triple/.test(m)) k = 'err_quote';
    else if (/never closed|unexpected EOF/.test(m)) k = 'err_open';
    else if (/unmatched/.test(m)) k = 'err_close';
    else if (/Missing parentheses in call to 'print'/.test(m)) k = 'err_printparen';
    else if (/cannot assign to/.test(m)) k = 'err_left';
    else if (/indent/.test(m)) k = 'err_indent';
    else if (/forgot a comma/.test(m)) k = 'err_comma';
    else k = 'err_syntax';
  }
  else if (e.type === 'TypeError') k = 'err_type';
  return { short: L(k, v), raw: e.type + (m ? ': ' + m : ''), line: e.line };
}
const shown = (r) => /^'.*'$/s.test(r) && !r.slice(1, -1).includes('"') ? '"' + r.slice(1, -1) + '"' : r;
let tt;
function toast(html) { const t = $('#toast'); t.innerHTML = html; t.classList.add('on'); clearTimeout(tt); tt = setTimeout(() => t.classList.remove('on'), 2800); }

// ---------- scene ----------
let front = 'bgA';
function setBg() {
  const key = (world.lamp ? '1' : '0') + (st.doorOpen ? '1' : '0');
  const other = front === 'bgA' ? 'bgB' : 'bgA', cur = $('#' + front), nxt = $('#' + other);
  if (cur.dataset.k === key) return;
  nxt.style.transition = 'none'; nxt.style.opacity = 0; nxt.style.zIndex = 2; cur.style.zIndex = 1;
  nxt.src = IMG[key]; nxt.dataset.k = key; front = other;
  const go = () => { void nxt.offsetWidth; nxt.style.transition = ''; nxt.style.opacity = 1; };
  (nxt.decode ? nxt.decode() : Promise.resolve()).then(go, go);
}
function buildScene() {
  const layer = $('#layer'); layer.innerHTML = '';
  TABS.forEach((t, i) => {
    const r = rect(t.id), lines = t.code.split('\n'), m = Math.max(...lines.map(l => l.length));
    const fs = Math.min(r.w * 100 / (m * 0.62 + 1.5), r.h * 56.25 / (lines.length * 1.4 + 0.9));
    const ins = el('div', { class: 'ins' }, `<pre style="font-size:${fs.toFixed(3)}cqw">${esc(t.code)}</pre>`); place(ins, r); layer.append(ins);
    const n = el('div', { class: 'num' + (st.read[t.id] ? ' read' : ''), id: 'num-' + t.id }, String(i + 1));
    n.style.left = (r.x + r.w / 2) * 100 + '%'; n.style.top = (r.y - 0.018) * 100 + '%'; layer.append(n);
    const h = el('button', { class: 'hot', 'data-k': t.id, 'aria-label': L('tablet') + ' ' + (i + 1), onclick: () => showTablet(i) });
    place(h, r, [0.01, 0.05, 0.01, 0.035]); layer.append(h);
  });
  const so = rect('Output');
  const scr = el('div', { class: 'screen', id: 'screen' }); place(scr, so); layer.append(scr);
  const sh = el('button', { class: 'hot', 'data-k': 'stone', 'aria-label': L('stone_h'), onclick: () => showStone() }); place(sh, so, [0.018, 0.06, 0.018, 0.1]); layer.append(sh);
  const pr = rect('Plaque'), dw = rect('DoorWay');
  const pl = el('div', { class: 'plaque', id: 'plaque' }); place(pl, pr); layer.append(pl);
  const x0 = Math.min(dw.x, pr.x), x1 = Math.max(dw.x + dw.w, pr.x + pr.w);
  const dh = el('button', { class: 'hot', 'data-k': 'door', 'aria-label': L('door_h'), onclick: () => showDoor() });
  place(dh, { x: x0, y: pr.y, w: x1 - x0, h: dw.y + dw.h - pr.y }, [0.008, 0.02, 0.008, 0.01]); layer.append(dh);
  const lr = rect('Lamp');
  const lh = el('button', { class: 'hot', 'data-k': 'lamp', 'aria-label': L('lamp_h'), onclick: () => showLamp() }); place(lh, lr, [0.012, 0.03, 0.012, 0.02]); layer.append(lh);
  renderPlaque(); idleScreen();
}
function select(k) { document.querySelectorAll('.hot').forEach(h => h.classList.toggle('sel', h.dataset.k === k)); }
let typing = 0;
const reduce = matchMedia('(prefers-reduced-motion: reduce)').matches;
function typeScreen(lines, instant) {
  const scr = $('#screen'); if (!scr) return;
  const id = ++typing; scr.innerHTML = '';
  if (instant || reduce) { lines.forEach(l => scr.append(el('div', { class: 'ln ' + (l.cls || '') }, esc(l.t)))); scr.append(el('div', { class: 'ln cur' })); trim(scr); return; }
  const total = lines.reduce((a, l) => a + l.t.length, 0), step = Math.max(6, Math.min(32, 900 / Math.max(1, total)));
  let li = 0, ci = 0, cur = null;
  const tick = () => {
    if (id !== typing) return;
    if (li >= lines.length) { scr.append(el('div', { class: 'ln cur' })); trim(scr); return; }
    const l = lines[li];
    if (!cur) { cur = el('div', { class: 'ln ' + (l.cls || '') }); scr.append(cur); trim(scr); }
    ci++; cur.textContent = l.t.slice(0, ci);
    if (ci >= l.t.length) { li++; ci = 0; cur = null; }
    setTimeout(tick, step);
  };
  tick();
}
function trim(scr) { while (scr.children.length > 6) scr.firstChild.remove(); }
function idleScreen() {
  if (Stone.st === 'waking') typeScreen([{ t: L('waking'), cls: 'dim' }], true);
  else if (Stone.st === 'failed') typeScreen([{ t: L('wake_fail_short'), cls: 'err' }], true);
  else if (Stone.st === 'ready') typeScreen(world.lines || [{ t: L('ready'), cls: 'dim' }], true);
}
function renderPlaque() {
  const p = $('#plaque'); if (!p) return;
  const v = world.door, ok = st.doorOpen || v === DOOR_WORD;
  const res = v == null ? '?' : (v.length > 12 ? v.slice(0, 11) + '…' : v);
  p.innerHTML = `<div>print(door)</div><div class="res ${ok ? 'ok' : ''}">→ ${esc(res)}</div>`;
}

// ---------- speaking ----------
async function speak(code) {
  if (Stone.st !== 'ready') { toast(esc(Stone.st === 'failed' ? L('wake_fail_short') : L('waking'))); return null; }
  if (busy) return null;
  busy = true; document.querySelectorAll('#panel .btn').forEach(b => b.disabled = true);
  const slow = setTimeout(() => typeScreen([{ t: '…', cls: 'dim' }], true), 250);
  let r;
  try { r = await Stone.call('turn', code); }
  catch (e) { busy = false; world.lines = [{ t: L('too_long_short'), cls: 'err' }]; typeScreen(world.lines); return { timeout: true }; }
  finally { clearTimeout(slow); busy = false; document.querySelectorAll('#panel .btn').forEach(b => b.disabled = false); }
  world.spoke = true; world.vars = r.vars || {};
  const lines = [];
  if (r.main.out) r.main.out.replace(/\n$/, '').split('\n').forEach(t => lines.push({ t }));
  if (r.main.err) lines.push({ t: explain(r.main.err).short, cls: 'err' });
  world.lines = lines.length ? lines : [{ t: '……', cls: 'dim' }];
  typeScreen(world.lines);
  const changes = [];
  const lampNow = world.vars.lamp === "'on'";
  if (lampNow !== world.lamp) { world.lamp = lampNow; changes.push(L(lampNow ? 'lamp_on' : 'lamp_off')); }
  const dOut = r.door.err ? null : r.door.out.replace(/\n$/, '');
  world.door = dOut;
  let opened = false;
  if (!st.doorOpen && dOut === DOOR_WORD) { st.doorOpen = true; opened = true; save(); }
  renderPlaque(); setBg();
  const found = [];
  glyphsIn(code).forEach(g => { if (!st.seen[g]) { st.seen[g] = true; found.push(g); } });
  if (found.length) { st.nbNew = true; save(); }
  if (found.length) toast(esc(L('new_signs')) + ' ' + found.map(g => `<code>${esc(GSHOW[g])}</code>`).join('&nbsp;&nbsp;&nbsp;'));
  if (opened) setTimeout(() => toast(esc(L('door_opened_toast'))), found.length ? 2900 : 0);
  updateTop();
  return { r, changes, opened, dOut, multi: code.includes('\n') };
}
function resultHTML(o, pred) {
  const m = o.r.main; let h = '<div class="said">';
  if (m.out) h += `<div class="lbl">${L('stone_said')}</div><div class="out">${esc(m.out.replace(/\n$/, ''))}</div>`;
  if (m.err) {
    const x = explain(m.err);
    h += `<div class="lbl">${L(m.out ? 'then' : 'stone_said')}</div><div class="err">${esc(x.short)}</div><div class="raw">${esc(L('python_says'))}: ${esc(x.raw)}${x.line && o.multi ? ' · ' + esc(L('line', { n: x.line })) : ''}</div>`;
  }
  if (!m.out && !m.err) h += `<div class="quiet">${L('stone_silent')}</div>`;
  h += '</div>';
  if (pred) {
    const norm = s => s.replace(/[\s,\uFF0C\u3001"'“”]+/g, '').toLowerCase();
    const ok = !m.err && norm(pred) === norm(m.out || '');
    h += `<p class="note">${L('you_predicted')}: <code class="w">${esc(pred)}</code> ${ok ? `<span class="good">${L('pred_ok')}</span>` : ''}</p>`;
  }
  o.changes.forEach(c => { h += `<p class="note"><b>${esc(c)}</b></p>`; });
  return h;
}
function doorNote(o, code) {
  if (!(st.doorSeen || /\bdoor\b/.test(code))) return '';
  if (o.opened) return `<p class="note good">${L('door_open')}</p>`;
  if (st.doorOpen) return '';
  if (o.dOut == null) return `<p class="note">${L('door_unknown')}</p>`;
  return `<p class="note">${esc(L('door_heard', { v: o.dOut === '' ? '“ ”' : o.dOut }))}</p>`;
}
function afterRun(o) { checkUnlock(); if (o && o.opened) setTimeout(showDone, 1800); }

// ---------- panel views ----------
function setView(fn, args) { view = { fn, args }; }
function showIntro() {
  setView(showIntro, []); select(null);
  $('#panel').innerHTML = `<div class="card one"><div><div class="h">${L('intro_h')}</div><p class="note">${L('intro')}</p><div class="row"><button class="btn" id="go">${L('start')}</button></div></div></div>`;
  $('#go').onclick = () => { st.intro = true; save(); showHint(); };
}
function showHint() {
  if (!st.intro) return showIntro();
  setView(showHint, []); select(null);
  const n = Object.keys(st.read).length, g = GL.filter(x => st.seen[x]).length;
  const chk = st.confirmed ? L('st_done') : unlocked() ? L('st_open') : L('st_locked');
  $('#panel').innerHTML = `<div class="card"><div><div class="h">${L('hint_h')}</div><p class="note">${L('hint')}</p></div>
    <ul class="stat"><li>${L('st_tabs')}<b>${n}/5</b></li><li>${L('st_signs')}<b>${g}/5</b></li><li>${L('st_check')}<b>${chk}</b></li><li>${L('st_door')}<b>${st.doorOpen ? L('door_opened') : L('door_shut')}</b></li></ul></div>`;
}
function showTablet(i) {
  const t = TABS[i]; setView(showTablet, [i]); select(t.id); if (!st.intro) { st.intro = true; save(); }
  $('#panel').innerHTML = `<div class="card"><div>
      <div class="h"><span class="tag">${i + 1}</span>${L('tablet')} ${i + 1}</div>
      <pre class="code">${hl(t.code)}</pre>
      <div class="row"><input class="in" id="pred" autocomplete="off" placeholder="${esc(L('predict_ph'))}"><button class="btn" id="readBtn">${L('read_btn')} ▶</button></div>
    </div><div id="res"></div></div>`;
  fillTab(i);
  $('#pred').onkeydown = (e) => { if (e.key === 'Enter') $('#readBtn').click(); };
  $('#readBtn').onclick = async () => {
    const pred = $('#pred').value.trim();
    const o = await speak(t.code); if (!o || o.timeout) return;
    st.read[t.id] = true; save(); updateTop();
    const n = $('#num-' + t.id); if (n) n.classList.add('read');
    world.tabRes[i] = () => resultHTML(o, pred);
    if (view.fn === showTablet && view.args[0] === i) fillTab(i);
    afterRun(o);
  };
}
function fillTab(i) {
  const r = $('#res'); if (!r) return;
  if (!world.tabRes[i]) { r.innerHTML = `<p class="note">${L('tablet_hint')}</p>`; return; }
  r.innerHTML = world.tabRes[i]() + `<div class="row"><button class="btn alt" id="copyBtn">${L('copy_btn')}</button></div>`;
  $('#copyBtn').onclick = () => showStone(TABS[i].code);
}
function showStone(prefill) {
  setView(showStone, []); select('stone'); if (!st.intro) { st.intro = true; save(); }
  if (prefill != null) { world.draft = prefill; world.stoneRes = null; }
  const ready = Stone.st === 'ready';
  $('#panel').innerHTML = `<div class="card"><div>
      <div class="h"><span class="tag">▶</span>${L('stone_h')}</div>
      <textarea class="ed" id="ed" spellcheck="false" autocapitalize="off" autocomplete="off" autocorrect="off" placeholder="${esc(L('stone_ph'))}"></textarea>
      <div class="row"><button class="btn" id="spk" ${ready ? '' : 'disabled'}>${L('speak_btn')} ▶ <span class="k">${isMac ? '⌘' : 'Ctrl'}+Enter</span></button><button class="btn alt" id="fgt" ${ready ? '' : 'disabled'}>${L('forget_btn')}</button></div>
    </div><div><div id="res">${Stone.st === 'failed' ? `<p class="note bad">${L('wake_fail')}</p><div class="row"><button class="btn alt" id="retry">${L('retry')}</button></div>` : world.stoneRes ? world.stoneRes() : `<p class="note">${ready ? L('stone_hint') : L('waking')}</p>`}</div>
      <div class="lbl" style="margin-top:10px">${L('remembers')}</div><div class="jars" id="jars"></div></div></div>`;
  const ed = $('#ed'); ed.value = world.draft || '';
  ed.oninput = () => { world.draft = ed.value; };
  ed.onkeydown = (e) => {
    if (e.key === 'Enter' && (e.metaKey || e.ctrlKey)) { e.preventDefault(); $('#spk').click(); }
    else if (e.key === 'Tab') { e.preventDefault(); const a = ed.selectionStart; ed.setRangeText('    ', a, ed.selectionEnd, 'end'); world.draft = ed.value; }
  };
  if (prefill != null) { ed.focus(); ed.setSelectionRange(ed.value.length, ed.value.length); }
  $('#spk').onclick = async () => {
    const code = ed.value; if (!code.trim()) { ed.focus(); return; }
    const o = await speak(code); if (!o) return;
    world.stoneRes = o.timeout ? () => `<p class="note bad">${L('too_long')}</p>` : () => resultHTML(o, '') + doorNote(o, code);
    if (view.fn === showStone) { const r = $('#res'); if (r) r.innerHTML = world.stoneRes(); renderJars(); }
    if (!o.timeout) afterRun(o);
  };
  $('#fgt').onclick = async () => {
    if (Stone.st !== 'ready' || busy) return;
    try { await Stone.call('reset'); } catch (e) { return; }
    world.vars = {}; world.lamp = false; world.door = null; setBg(); renderPlaque(); renderJars();
    world.lines = [{ t: L('forgot'), cls: 'dim' }]; typeScreen(world.lines);
    world.stoneRes = () => `<p class="note">${L('forgot')}</p>`; $('#res').innerHTML = world.stoneRes();
  };
  const rt = $('#retry'); if (rt) rt.onclick = () => Stone.start();
  renderJars();
}
function renderJars() {
  const j = $('#jars'); if (!j) return;
  const ks = Object.keys(world.vars);
  j.innerHTML = ks.length ? ks.map(k => `<span class="jar"><b>${esc(k)}</b>${esc(shown(world.vars[k]))}</span>`).join('') : `<span class="muted">${L('none_yet')}</span>`;
}
function showDoor() {
  setView(showDoor, []); select('door'); if (!st.intro) st.intro = true;
  st.doorSeen = true; save();
  const now = st.doorOpen ? `<p class="note good">${L('door_is_open')}</p>` : `<p class="note">${esc(L('door_now', { v: world.door == null ? L('door_nothing') : (world.door === '' ? '“ ”' : world.door) }))}</p>`;
  $('#panel').innerHTML = `<div class="card"><div>
      <div class="h"><span class="tag">⌂</span>${L('door_h')}</div><p class="note">${L('door_txt')}</p>
      <div class="row"><pre class="code">${hl('print(door)')}</pre></div></div>
    <div><p class="note">${L('door_wants')}: <code class="w">${DOOR_WORD}</code></p>${now}
      <div class="row"><button class="btn" id="goStone">${L('door_go')}</button></div></div></div>`;
  $('#goStone').onclick = () => showStone();
}
function showLamp() {
  setView(showLamp, []); select('lamp'); if (!st.intro) { st.intro = true; save(); }
  $('#panel').innerHTML = `<div class="card one"><div><div class="h"><span class="tag">✦</span>${L('lamp_h')}</div><p class="note">${L('lamp_txt')} <b>${L(world.lamp ? 'lamp_is_on' : 'lamp_is_off')}</b></p></div></div>`;
}
function glossHTML() {
  return `<div class="lbl">${L('gloss_h')}</div><div class="gloss">${GL.map(g => `<code>${esc(GSHOW[g])}</code><span>${L('g_' + g)}</span>`).join('')}</div>`;
}
function showDone() {
  setView(showDone, []); select('door');
  $('#panel').innerHTML = `<div class="card"><div>
      <div class="h"><span class="tag">✓</span>${L('done_h')}</div><p class="note">${L('done_txt')}</p><p class="note">${L('next_floor')}</p>
      <div class="row"><button class="btn alt" id="stay">${L('stay')}</button>${st.confirmed ? '' : `<button class="btn" id="onb">${L('open_nb')}</button>`}</div>
    </div><div>${st.confirmed ? glossHTML() : `<p class="note">${L('done_nb')}</p>`}</div></div>`;
  $('#stay').onclick = () => showHint();
  const b = $('#onb'); if (b) b.onclick = openNb;
}

// ---------- notebook ----------
const unlocked = () => GL.every(g => st.seen[g]) && Object.keys(st.read).length >= 4;
function checkUnlock() {
  if (unlocked() && !st.unlockedSeen) { st.unlockedSeen = true; st.nbNew = true; save(); updateTop(); setTimeout(() => toast(esc(L('nb_unlocked'))), 3000); }
}
function openNb() { st.nbNew = false; save(); updateTop(); renderNb(); $('#nb').hidden = false; const c = $('#nbClose'); if (c) c.focus(); }
function closeNb() { $('#nb').hidden = true; selChip = null; if (view.fn === showDone || view.fn === showHint) view.fn(...view.args); }
function renderNb() {
  const left = GL.map(g => {
    const seen = st.seen[g];
    return `<div class="gl ${seen ? '' : 'unseen'}"><div class="g">${seen ? esc(GSHOW[g]) : '?'}</div><div>${seen
      ? `<input class="in" style="width:100%" data-g="${g}" placeholder="${esc(L('guess_ph'))}" value="${esc(st.guess[g] || '')}">${g === 'name' ? `<div class="sub">${L('name_sub')}</div>` : ''}`
      : `<div class="muted" style="line-height:42px">${L('unseen')}</div>`}</div>${st.confirmed && seen ? `<div class="mean">${L('m_' + g)}</div>` : ''}</div>`;
  }).join('');
  const nRead = Object.keys(st.read).length, nSeen = GL.filter(g => st.seen[g]).length;
  let right;
  if (!unlocked() && !st.confirmed) right = `<div class="locked">${L('nb_locked', { n: nRead, g: nSeen })}</div>`;
  else {
    const used = Object.values(st.placed);
    right = `<p class="note">${L(st.confirmed ? 'nb_done' : 'nb_instr')}</p><div class="pics">${PICS.map((g, i) => {
      const p = st.placed[i];
      return `<div class="pic" data-i="${i}" role="button" tabindex="0" aria-label="picture ${i + 1}">${SVG[g]}<div class="slot ${p ? 'full' : ''}">${p ? esc(GSHOW[p]) : ''}</div>${st.confirmed ? `<div class="cap">${L('cap_' + g)}</div>` : ''}</div>`;
    }).join('')}</div>${st.confirmed ? '' : `<div class="tray">${GL.filter(g => !used.includes(g)).map(g => `<button class="chip ${selChip === g ? 'sel' : ''}" draggable="true" data-g="${g}">${esc(GSHOW[g])}</button>`).join('')}</div>
      <div class="row"><button class="btn" id="chk" ${used.length === 5 ? '' : 'disabled'}>${L('check')}</button><span class="verdict" id="verdict"></span></div>`}`;
  }
  const book = $('#book');
  book.innerHTML = `<button class="close" id="nbClose" aria-label="close">×</button>
    <div class="page"><h2>${L('nb_glyphs')}</h2><p class="muted" style="margin:0 0 4px">${L('nb_glyphs_sub')}</p>${left}</div>
    <div class="page"><h2>${L('nb_verify')}${st.confirmed ? `<span class="stamp">${L('stamp')}</span>` : ''}</h2>${right}</div>`;
  $('#nbClose').onclick = closeNb;
  book.querySelectorAll('input[data-g]').forEach(inp => { inp.oninput = () => { st.guess[inp.dataset.g] = inp.value; save(); }; });
  if (st.confirmed) return;
  book.querySelectorAll('.chip').forEach(c => {
    c.onclick = () => { selChip = selChip === c.dataset.g ? null : c.dataset.g; book.querySelectorAll('.chip').forEach(x => x.classList.toggle('sel', x.dataset.g === selChip)); };
    c.ondragstart = (e) => { e.dataTransfer.setData('text/plain', c.dataset.g); selChip = c.dataset.g; };
  });
  book.querySelectorAll('.pic').forEach(p => {
    const i = +p.dataset.i;
    const put = (g) => { for (const k in st.placed) if (st.placed[k] === g) delete st.placed[k]; st.placed[i] = g; selChip = null; save(); renderNb(); };
    p.onclick = () => { if (selChip) put(selChip); else if (st.placed[i]) { delete st.placed[i]; save(); renderNb(); } };
    p.onkeydown = (e) => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); p.click(); } };
    p.ondragover = (e) => { e.preventDefault(); p.classList.add('drop'); };
    p.ondragleave = () => p.classList.remove('drop');
    p.ondrop = (e) => { e.preventDefault(); const g = e.dataTransfer.getData('text/plain'); if (GL.includes(g)) put(g); };
  });
  const chk = $('#chk');
  if (chk) chk.onclick = () => {
    const right = PICS.filter((g, i) => st.placed[i] === g).length;
    if (right === 5) { st.confirmed = true; save(); renderNb(); toast(esc(L('confirmed'))); updateTop(); return; }
    st.tries++; save();
    const v = $('#verdict'); v.className = 'verdict bad'; v.textContent = st.tries >= 2 ? L('n_right', { n: right }) : L('not_yet');
    book.classList.remove('shake'); void book.offsetWidth; book.classList.add('shake');
  };
}

// ---------- top bar, language, reset ----------
function updateTop() {
  $('#dots').innerHTML = TABS.map(t => `<i class="${st.read[t.id] ? 'on' : ''}"></i>`).join('');
  $('#nbDot').classList.toggle('on', !!st.nbNew);
}
function applyLang() {
  document.documentElement.lang = 'en';
  document.querySelectorAll('[data-s]').forEach(e => { e.textContent = L(e.dataset.s); });
  document.title = 'SSDS Lab · ' + L('title') + ' · ' + L('floor');
}
$('#nbBtn').onclick = openNb;
$('#layer').addEventListener('click', (e) => { if (e.target.id === 'layer') showHint(); });
$('#nb').addEventListener('click', (e) => { if (e.target.id === 'nb') closeNb(); });
document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && !$('#nb').hidden) closeNb(); });
$('#resetBtn').onclick = async () => {
  if (!confirm(L('reset_q'))) return;
  st = fresh(); save(); Object.assign(world, { draft: null, spoke: false, lines: null, stoneRes: null, tabRes: {} });
  if (Stone.st === 'ready') { try { await Stone.call('reset'); } catch (e) {} }
  world.vars = {}; world.lamp = false; world.door = null;
  setBg(); buildScene(); updateTop(); showIntro();
};

// ---------- start ----------
$('#bgA').src = IMG[(st.doorOpen ? '01' : '00')]; $('#bgA').dataset.k = st.doorOpen ? '01' : '00';
applyLang(); buildScene(); updateTop();
if (st.intro) showHint(); else showIntro();
Stone.start();
})();
