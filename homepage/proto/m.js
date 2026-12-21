// Phone homepage (12-17): drag the city sideways, tap a plate for its card, "List view" for a list,
// "Lift the block" for the machine room. Section pages open after the same push-in as on the desktop.
// A, U (plate anchors in a 1440 x 900 frame of the tall renders), ROWS and window.SSDS are set by m.html / info.js.
(() => {
  const PHONE = matchMedia('(max-width: 600px)');
  PHONE.addEventListener('change', e => { if (!e.matches) location.replace('index.html'); });
  const S = window.SSDS, UK = S.UNDER_KEYS, $ = id => document.getElementById(id);
  const app = $('app'), city = $('city'), cityfx = $('cityfx'), imgHome = $('imgHome'), imgUnder = $('imgUnder'), spot = $('spot');
  const sheet = $('sheet'), dim = $('dim'), fade = $('fade'), toastEl = $('toast'), list = $('list'), panel = $('mpanel');
  const liftBtn = $('liftBtn'), dots = [...document.querySelectorAll('.dots button')];
  const signs = [...document.querySelectorAll('.sign')];
  const AR = 1560 / 1688;                 // the tall renders
  let cw = 0, ch = 0, vw = 0, offset = 0, snaps = [0], state = 'home', busy = false, openK = null, toastT = null, lastDrag = 0;

  // ---- size the city to the screen height; two resting places: left half and right half
  const P = (k, layer) => { const a = (layer === 'under' ? U : A)[k]; return [a[0] / 1440 * cw, a[1] / 900 * ch]; };
  const layerOf = k => (UK.includes(k) ? 'under' : 'home');
  function layout() {
    vw = app.clientWidth; const vh = app.clientHeight;
    ch = vh; cw = Math.round(vh * AR);
    if (cw < vw) { cw = vw; ch = Math.round(vw / AR); }
    for (const el of [city, cityfx]) { el.style.width = cw + 'px'; el.style.height = ch + 'px'; el.style.top = Math.round((vh - ch) / 2) + 'px'; }
    snaps = cw - vw > 8 ? [Math.min(Math.round(cw * 0.051), cw - vw), cw - vw] : [0];
    for (const s of signs) { const [x, y] = P(s.dataset.k, s.dataset.layer); s.style.left = x + 'px'; s.style.top = (y + 4) + 'px'; }
    const [sx, sy] = P('nextgame', 'home');                         // the painted "?" sign
    const q = ch / 812;                                               // measured on a 812 px tall city: the glyph's middle is 23 px under the anchor
    Object.assign(spot.style, { left: Math.round(sx - 24 * q) + 'px', top: Math.round(sy - 16 * q) + 'px', width: Math.round(48 * q) + 'px', height: Math.round(78 * q) + 'px' });
    dots.forEach((d, i) => { d.hidden = i >= snaps.length; });
    setOffset(nearest(offset), false);
  }
  const nearest = o => snaps.reduce((b, s) => (Math.abs(s - o) < Math.abs(b - o) ? s : b), snaps[0]);
  const snapFor = x => snaps.reduce((b, s) => (Math.abs(x - s - vw / 2) < Math.abs(x - b - vw / 2) ? s : b), snaps[0]);
  function setOffset(o, animate) {
    offset = o;
    for (const el of [city, cityfx]) {
      el.style.transition = animate ? 'transform .38s cubic-bezier(.2, .8, .2, 1)' : 'none';
      el.style.transform = `translate3d(${-o}px, 0, 0)`;
    }
    const i = snaps.indexOf(nearest(o)); dots.forEach((d, j) => d.classList.toggle('on', j === i));
  }
  addEventListener('resize', layout);
  dots.forEach((d, i) => d.addEventListener('click', () => { if (snaps[i] !== undefined) setOffset(snaps[i], true); }));

  // ---- drag sideways (mouse or finger); a short press without moving is a tap
  let drag = null;
  city.addEventListener('pointerdown', e => {
    if (busy || openK || e.button > 0) return;
    drag = { x0: e.clientX, o0: offset, id: e.pointerId, moved: false };
  });
  addEventListener('pointermove', e => {
    if (!drag || e.pointerId !== drag.id) return;
    const dx = e.clientX - drag.x0;
    if (!drag.moved && Math.abs(dx) > 6) { drag.moved = true; city.setPointerCapture(e.pointerId); city.classList.add('drag'); hideToast(); }
    if (!drag.moved) return;
    let o = drag.o0 - dx; const lo = snaps[0], hi = snaps[snaps.length - 1];
    if (o < lo) o = lo - (lo - o) / 3; else if (o > hi) o = hi + (o - hi) / 3;     // gives a little at the ends
    setOffset(o, false);
  });
  function endDrag(e) {
    if (!drag || e.pointerId !== drag.id) return;
    const d = drag; drag = null; city.classList.remove('drag');
    if (!d.moved) return;
    lastDrag = performance.now();
    const dx = e.clientX - d.x0;
    let to = nearest(offset);
    if (snaps.length > 1 && Math.abs(dx) > 40) to = dx < 0 ? snaps[snaps.length - 1] : snaps[0];
    setOffset(to, true);
  }
  addEventListener('pointerup', endDrag); addEventListener('pointercancel', endDrag);

  // ---- tap a plate: card from the bottom
  function openSheet(k) {
    const [t, p, acts] = S.INFO[k];
    sheet.querySelector('h2').textContent = t;
    sheet.querySelector('p').textContent = p;
    const nx = sheet.querySelector('.nx'), next = S.NEXT[k];
    nx.style.display = next ? '' : 'none';
    if (next) { nx.textContent = next[0]; const b = document.createElement('b'); b.textContent = next[1]; nx.append(b); }
    const box = sheet.querySelector('.acts'); box.textContent = '';
    for (const [txt, go, main] of acts) {
      const el = document.createElement(main ? 'button' : 'a');
      if (main) el.className = 'b red';
      el.textContent = txt; el.addEventListener('click', () => act(k, go)); box.append(el);
    }
    // bring the plate fully on screen first if it sits at the edge
    const [x] = P(k, layerOf(k));
    if (x - offset < 44 || x - offset > vw - 44) setOffset(snapFor(x), true);
    openK = k;
    signs.forEach(s => s.classList.toggle('on', s.dataset.k === k));
    spot.classList.toggle('on', k === 'nextgame');
    const src = k === 'nextgame' ? spot : signs.find(s => s.dataset.k === k);
    cityfx.textContent = '';
    if (src) {
      const c = src.cloneNode(true); c.removeAttribute('tabindex'); c.removeAttribute('id'); c.setAttribute('aria-hidden', 'true');
      if (src === spot) Object.assign(c.style, {           // the "?" is painted, so the copy carries that piece of the picture
        backgroundImage: imgHome.style.backgroundImage, backgroundSize: `${cw}px ${ch}px`,
        backgroundPosition: `${-parseFloat(spot.style.left)}px ${-parseFloat(spot.style.top)}px` });
      cityfx.append(c);
    }
    dim.classList.add('show'); sheet.style.transform = ''; sheet.classList.add('show');
    closePanel(); hideToast();
    setTimeout(() => (sheet.querySelector('.acts .b') || sheet).focus({ preventScroll: true }), 50);
  }
  function closeSheet() {
    if (!openK) return;
    openK = null; sheet.style.transform = ''; sheet.classList.remove('show'); dim.classList.remove('show');
    signs.forEach(s => s.classList.remove('on')); spot.classList.remove('on'); cityfx.textContent = '';
  }
  for (const s of signs) {
    const go = () => { if (!busy && performance.now() - lastDrag > 80) openSheet(s.dataset.k); };
    s.addEventListener('click', go);
    s.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); go(); } });
  }
  spot.addEventListener('click', () => { if (!busy && performance.now() - lastDrag > 80) openSheet('nextgame'); });
  dim.addEventListener('click', closeSheet);
  addEventListener('keydown', e => { if (e.key === 'Escape') { closeSheet(); closePanel(); } });
  // drag the card down to close it
  let sd = null;
  sheet.addEventListener('pointerdown', e => { if (!e.target.closest('button, a')) sd = { y0: e.clientY, id: e.pointerId }; });
  sheet.addEventListener('pointermove', e => {
    if (!sd || e.pointerId !== sd.id) return;
    const dy = Math.max(0, e.clientY - sd.y0);
    if (dy > 4) { sheet.setPointerCapture(e.pointerId); sheet.style.transition = 'none'; sheet.style.transform = `translateY(${dy}px)`; }
  });
  const endSheet = e => {
    if (!sd || e.pointerId !== sd.id) return;
    const dy = e.clientY - sd.y0; sd = null; sheet.style.transition = '';
    if (dy > 70) closeSheet(); else sheet.style.transform = '';
  };
  sheet.addEventListener('pointerup', endSheet); sheet.addEventListener('pointercancel', endSheet);

  // ---- what the card buttons do
  function act(k, go) {
    if (busy) return;
    if (go === 'lift') { closeSheet(); return setTimeout(lift, 180); }
    if (go === 'demo') return leave(k, S.DEMO);
    if (go === 'soon-games') return toast('The Games page is not made yet.', ['Play the Decipher Tower demo', () => leave('games', S.DEMO)]);
    if (go.startsWith('soon:')) return toast(go.slice(5) + ' is not made yet.');
    leave(k, go);
  }
  // push in on the plate's building, then open the page
  function leave(k, url) {
    busy = true; hideToast(); closePanel();
    if (openK) { sheet.style.transition = 'transform .2s ease-in'; sheet.style.transform = 'translateY(105%)'; dim.classList.remove('show'); }
    app.classList.add('leaving');
    const lay = layerOf(k), [x, y] = P(k, lay), img = lay === 'under' ? imgUnder : imgHome;
    img.style.transformOrigin = `${x}px ${y}px`;
    img.style.transition = 'transform .72s cubic-bezier(.55, 0, .85, .25)';
    requestAnimationFrame(() => { img.style.transform = 'scale(2.4)'; });
    fade.style.transition = 'opacity .3s ease-in .45s'; fade.style.opacity = '1';
    setTimeout(() => { location.href = url.startsWith('gh-') ? `${url}?from=${k}` : url; }, 780);
  }
  function goPage(url) {
    busy = true; hideToast();
    fade.style.transition = 'opacity .22s ease'; fade.style.opacity = '1';
    setTimeout(() => { location.href = url; }, 240);
  }

  // ---- lift the block / put it back
  function setState(st, instant) {
    state = st; const up = st === 'under';
    imgHome.style.transition = instant ? 'none' : `transform .9s cubic-bezier(.65, 0, .35, 1), opacity .6s ease ${up ? '.25s' : '0s'}`;
    imgUnder.style.transition = instant ? 'none' : `transform .9s cubic-bezier(.65, 0, .35, 1), opacity .6s ease ${up ? '0s' : '.25s'}`;
    imgHome.style.transformOrigin = imgUnder.style.transformOrigin = '50% 50%';
    imgHome.style.transform = up ? 'translateY(-26%) scale(.96)' : 'none';
    imgHome.style.opacity = up ? '0' : '1';
    imgUnder.style.transform = up ? 'none' : 'translateY(18%) scale(1.04)';
    imgUnder.style.opacity = up ? '1' : '0';
    for (const s of signs) s.classList.toggle('gone', (s.dataset.layer === 'under') !== up);
    spot.classList.toggle('gone', up);
    liftBtn.textContent = up ? 'Put the block back' : 'Lift the block';
  }
  function lift() { if (busy) return; busy = true; hideToast(); setState('under'); setTimeout(() => { busy = false; }, 950); }
  function lower() { if (busy) return; busy = true; hideToast(); setState('home'); setTimeout(() => { busy = false; }, 950); }
  liftBtn.addEventListener('click', () => { closeSheet(); state === 'home' ? lift() : lower(); });

  // ---- menu (About / Index / Add to the city)
  function closePanel() { panel.classList.remove('show'); $('menuBtn').setAttribute('aria-expanded', 'false'); }
  $('menuBtn').addEventListener('click', e => {
    e.stopPropagation(); const open = !panel.classList.contains('show');
    panel.classList.toggle('show', open); $('menuBtn').setAttribute('aria-expanded', String(open));
  });
  addEventListener('click', e => { if (!e.target.closest('#mpanel, #menuBtn')) closePanel(); });
  for (const a of document.querySelectorAll('[data-go]')) a.addEventListener('click', e => {
    e.preventDefault(); closePanel();
    const g = a.dataset.go;
    if (g === 'index') return goPage('gh-index.html?from=home');
    if (g === 'about') return toast('The About page is not made yet.');
    if (g === 'add') return toast('The “Add to the city” form is not made yet.');
  });

  // ---- list view
  const rows = [...list.querySelectorAll('.li')], inp = $('lsearch'), lempty = $('lempty');
  function showList(on) {
    list.classList.toggle('show', on); closeSheet(); closePanel(); hideToast();
    for (const b of list.querySelectorAll('.tog button')) b.classList.toggle('on', (b.dataset.v === 'list') === on);
    for (const b of document.querySelectorAll('.tog button')) b.setAttribute('aria-selected', String(b.classList.contains('on')));
  }
  $('listBtn').addEventListener('click', () => showList(true));
  list.querySelector('.mk').addEventListener('click', e => { e.preventDefault(); showList(false); });
  for (const b of list.querySelectorAll('.tog button')) b.addEventListener('click', () => showList(b.dataset.v === 'list'));
  inp.addEventListener('input', () => {
    const q = inp.value.trim().toLowerCase(); let n = 0;
    for (const r of rows) { const ok = !q || r.textContent.toLowerCase().includes(q); r.style.display = ok ? '' : 'none'; n += ok; }
    lempty.style.display = n ? 'none' : '';
  });
  for (const r of rows) r.addEventListener('click', e => {
    e.preventDefault();
    const k = r.dataset.k, go = S.PRIMARY[k];
    if (k === 'games') return toast('The Games page is not made yet.', ['Play the Decipher Tower demo', () => goPage(S.DEMO)]);
    if (k === 'hatch') return goPage('gh-machine.html?from=list');
    if (go.startsWith('soon:')) return toast(go.slice(5) + ' is not made yet.');
    goPage(`${go}?from=list`);
  });

  // ---- notice for things that are not built yet
  function toast(msg, link) {
    toastEl.textContent = msg;
    if (link) { const a = document.createElement('a'); a.textContent = link[0]; a.addEventListener('click', link[1]); toastEl.append(document.createElement('br'), a); }
    toastEl.classList.toggle('onlist', list.classList.contains('show'));
    toastEl.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(hideToast, link ? 5000 : 2600);
  }
  function hideToast() { toastEl.classList.remove('show'); }

  // ---- start: coming back from a section page = start pushed in on that plate, then pull back
  layout(); setState('home', true);
  const from = new URLSearchParams(location.search).get('from');
  if (from) { try { history.replaceState(null, '', location.pathname); } catch (e) { /* file:// pages may refuse */ } }
  if (from === 'list') {
    showList(true);
    fade.style.opacity = '1'; requestAnimationFrame(() => requestAnimationFrame(() => { fade.style.transition = 'opacity .3s ease-out'; fade.style.opacity = '0'; }));
  } else if (from && (A[from] || U[from])) {
    const lay = layerOf(from); if (lay === 'under') setState('under', true);
    const [x, y] = P(from, lay), img = lay === 'under' ? imgUnder : imgHome;
    setOffset(snapFor(x), false);
    img.style.transition = 'none'; img.style.transformOrigin = `${x}px ${y}px`; img.style.transform = 'scale(2.4)';
    fade.style.transition = 'none'; fade.style.opacity = '1';
    app.classList.add('arriving'); busy = true;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      img.style.transition = 'transform .9s cubic-bezier(.2, .7, .25, 1)'; img.style.transform = 'none';
      fade.style.transition = 'opacity .45s ease-out'; fade.style.opacity = '0';
      setTimeout(() => { app.classList.remove('arriving'); busy = false; }, 700);
    }));
  } else if (from) {
    fade.style.opacity = '1'; requestAnimationFrame(() => requestAnimationFrame(() => { fade.style.transition = 'opacity .3s ease-out'; fade.style.opacity = '0'; }));
  }
  // back with the browser's Back button: undo the push-in
  addEventListener('pageshow', e => {
    if (!e.persisted) return;
    app.classList.remove('leaving', 'arriving'); busy = false;
    setState(state, true); for (const img of [imgHome, imgUnder]) img.style.transformOrigin = '50% 50%';
    sheet.style.transition = ''; closeSheet();
    fade.style.transition = 'none'; fade.style.opacity = '0';
  });
})();
