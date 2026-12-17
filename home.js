// Clickable homepage prototype (12-17). Everything is placed in the 1440 x 900 design space; the stage is scaled to fit.
// Hover a plate: its card opens. Click a plate: the camera pushes in and the section page opens.
// "Machine room" plate, the lever, or scrolling down: the block lifts and shows the machine room underneath.
(() => {
  const W = 1440, H = 900;
  const DEMO = window.SSDS.DEMO;
  const $ = id => document.getElementById(id);
  const stage = $('stage'), bgHome = $('bgHome'), bgUnder = $('bgUnder'), card = $('card'), leader = $('leader');
  const lever = $('lever'), fade = $('fade'), toastEl = $('toast'), spot = $('spot');
  const signs = [...document.querySelectorAll('.sign')];
  const UNDER_KEYS = window.SSDS.UNDER_KEYS;
  let state = 'home', busy = false, hideT = null, scale = 1, toastT = null;

  const { INFO, PRIMARY } = window.SSDS;
  // cards with a fixed place, as in the approved stills; the others open beside their plate
  const FIXED = { events: [1120, 128, 298, 24], scrapers: [44, 330, 326, 0] };

  // ---- fit the 1440 x 900 stage into the window
  function fit() {
    scale = Math.min(innerWidth / W, innerHeight / H);
    stage.style.transform = `translate(${(innerWidth - W * scale) / 2}px, ${(innerHeight - H * scale) / 2}px) scale(${scale})`;
  }
  addEventListener('resize', fit); fit();
  // a phone-width window gets the phone homepage (m.html); index.html also checks this before it draws
  matchMedia('(max-width: 600px)').addEventListener('change', e => { if (e.matches) location.replace('m.html'); });

  // ---- plates
  function place(s, layer) {
    const p = (layer === 'under' ? U : A)[s.dataset.k];
    s.style.left = p[0] + 'px'; s.style.top = (p[1] + 4) + 'px';
  }
  for (const s of signs) { s.querySelector('.stem').style.height = s.dataset.h + 'px'; place(s, s.dataset.layer); }

  function rectOf(el) {          // element box in stage coordinates
    const s = stage.getBoundingClientRect(), b = el.getBoundingClientRect();
    return { l: (b.left - s.left) / scale, t: (b.top - s.top) / scale, r: (b.right - s.left) / scale, b: (b.bottom - s.top) / scale };
  }

  // put the card beside its plate where it covers no other plate, the "?" sign, the title, the links or the lever
  function placeCard(r, cw, ch, el) {
    const obst = [];
    for (const s of signs) if (!s.classList.contains('gone')) { const p = s.querySelector('.plate'); if (p !== el) obst.push(rectOf(p)); }
    if (!spot.classList.contains('gone') && spot !== el) obst.push(rectOf(spot));
    for (const q of ['.mark', '.links', '#lever']) obst.push(rectOf(document.querySelector(q)));
    const hit = (x, y) => obst.some(o => x < o.r + 6 && x + cw > o.l - 6 && y < o.b + 6 && y + ch > o.t - 6);
    const pref = (r.l + r.r) / 2 < 860 ? 'R' : 'L', y0 = r.t - 46;
    let best = null, cost = Infinity;
    for (const side of ['R', 'L']) for (const dx of [0, 60, 120, 180]) {        // beside the plate, a little further out if needed
      const x = side === 'R' ? r.r + 46 + dx : r.l - 46 - cw - dx;
      if (x < 16 || x + cw > W - 16) continue;
      for (let y = 104; y <= H - ch - 28; y += 6) {                              // nearest free height
        const c = Math.abs(y - y0) + 1.5 * dx + (side === pref ? 0 : 80);
        if (c < cost && !hit(x, y)) { best = [x, y]; cost = c; }
      }
    }
    return best || [pref === 'R' ? r.r + 46 : r.l - 46 - cw, Math.min(Math.max(y0, 104), H - ch - 28)];
  }

  function showCard(k, el) {
    clearTimeout(hideT);
    const [t, p, acts] = INFO[k];
    card.querySelector('h2').textContent = t;
    card.querySelector('p').textContent = p;
    card.querySelector('.acts').innerHTML = acts.map(([txt, go, main]) => `<a data-k="${k}" data-go="${go}"${main ? ' class="go"' : ''}>${txt}</a>`).join('');
    const f = FIXED[k];
    card.style.width = (f ? f[2] : 300) + 'px';
    card.style.setProperty('--halo-x', (f ? f[3] : 0) + 'px');
    const r = rectOf(el), cw = card.offsetWidth, ch = card.offsetHeight;
    let x, y;
    if (f) { x = f[0]; y = f[1]; }
    else [x, y] = placeCard(r, cw, ch, el);
    card.style.left = x + 'px'; card.style.top = y + 'px';
    card.classList.add('show');
    // lamp leader from the plate to the nearest side of the card
    const right = x > r.r, x0 = right ? r.r : r.l, y0 = (r.t + r.b) / 2;
    const x1 = right ? x : x + cw, y1 = Math.min(Math.max(y0, y + 30), y + ch - 30);
    leader.style.left = x0 + 'px'; leader.style.top = y0 + 'px';
    leader.style.width = Math.hypot(x1 - x0, y1 - y0) + 'px';
    leader.style.transform = `rotate(${Math.atan2(y1 - y0, x1 - x0)}rad)`;
    leader.classList.add('show');
    signs.forEach(s => s.classList.toggle('on', s.dataset.k === k));
    spot.classList.toggle('on', k === 'nextgame');
  }
  function hideCard() {
    clearTimeout(hideT);
    card.classList.remove('show'); leader.classList.remove('show');
    signs.forEach(s => s.classList.remove('on')); spot.classList.remove('on');
  }
  const hideSoon = () => { clearTimeout(hideT); hideT = setTimeout(hideCard, 280); };
  card.addEventListener('mouseenter', () => clearTimeout(hideT));
  card.addEventListener('mouseleave', hideSoon);

  for (const s of signs) {
    const k = s.dataset.k, plate = s.querySelector('.plate');
    s.addEventListener('mouseenter', () => { if (!busy) showCard(k, plate); });
    s.addEventListener('mouseleave', hideSoon);
    s.addEventListener('focus', () => { if (!busy) showCard(k, plate); });
    s.addEventListener('blur', hideSoon);
    s.addEventListener('click', () => act(k));
    s.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(k); } });
  }
  spot.addEventListener('mouseenter', () => { if (!busy) showCard('nextgame', spot); });
  spot.addEventListener('mouseleave', hideSoon);
  spot.addEventListener('focus', () => { if (!busy) showCard('nextgame', spot); });
  spot.addEventListener('click', () => act('nextgame'));
  card.addEventListener('click', e => { const a = e.target.closest('a[data-go]'); if (a) act(a.dataset.k, a.dataset.go); });

  // ---- actions
  function act(k, go) {
    if (busy) return;
    go = go || PRIMARY[k];
    if (go === 'lift') return state === 'home' ? lift() : null;
    if (go === 'demo') return leave(k, DEMO);
    if (go === 'soon-games') return toast('The Games page is not made yet.', ['Play the Decipher Tower demo', () => leave('games', DEMO)]);
    if (go.startsWith('soon:')) return toast(go.slice(5) + ' is not made yet.');
    leave(k, go);
  }

  // camera push toward the plate's building, then open the page
  function leave(k, url) {
    busy = true; hideCard(); hideToast();
    const under = state === 'under', p = (under ? U : A)[k] || [W / 2, H / 2], bg = under ? bgUnder : bgHome;
    stage.classList.add('leaving');
    bg.style.transformOrigin = `${p[0]}px ${p[1]}px`;
    bg.style.transition = 'transform .8s cubic-bezier(.55, 0, .85, .25)';
    requestAnimationFrame(() => { bg.style.transform = 'scale(2.6)'; });
    fade.style.transition = 'opacity .32s ease-in .5s'; fade.style.opacity = '1';
    setTimeout(() => { location.href = url.startsWith('gh-') ? `${url}?from=${k}` : url; }, 860);
  }
  function leaveFade(url) {
    busy = true; hideCard(); hideToast();
    fade.style.transition = 'opacity .28s ease'; fade.style.opacity = '1';
    setTimeout(() => { location.href = url; }, 300);
  }

  // ---- lift the block / put it back
  function setState(st, instant) {
    state = st;
    const up = st === 'under';
    if (instant) { bgHome.style.transition = bgUnder.style.transition = 'none'; }
    else {
      bgHome.style.transition = `transform 1.05s cubic-bezier(.65, 0, .35, 1), opacity .7s ease ${up ? '.3s' : '0s'}`;
      bgUnder.style.transition = `transform 1.05s cubic-bezier(.65, 0, .35, 1), opacity .7s ease ${up ? '0s' : '.3s'}`;
    }
    bgHome.style.transformOrigin = bgUnder.style.transformOrigin = '50% 50%';
    bgHome.style.transform = up ? 'translateY(-300px) scale(.94)' : 'none';
    bgHome.style.opacity = up ? '0' : '1';
    bgUnder.style.transform = up ? 'none' : 'translateY(260px) scale(1.06)';
    bgUnder.style.opacity = up ? '1' : '0';
    for (const s of signs) {
      if (instant) s.style.transition = 'none';
      if (s.dataset.layer === 'home') { place(s, up ? 'under' : 'home'); s.classList.toggle('gone', up); }
      else s.classList.toggle('gone', !up);
      if (instant) { void s.offsetWidth; s.style.transition = ''; }
    }
    spot.classList.toggle('gone', up);
    lever.classList.toggle('up', !up); lever.classList.toggle('down', up);
    lever.querySelector('b').textContent = up ? 'Put the block back' : 'Lift the block';
    lever.querySelector('span').textContent = up ? 'or scroll up' : 'to see the machine room underneath';
    lever.setAttribute('aria-label', up ? 'Put the block back' : 'Lift the block to see the machine room');
    if (instant) void bgHome.offsetWidth;
  }
  function lift() { if (busy || state === 'under') return; hideCard(); hideToast(); busy = true; setState('under'); setTimeout(() => { busy = false; }, 1100); }
  function lower() { if (busy || state === 'home') return; hideCard(); hideToast(); busy = true; setState('home'); setTimeout(() => { busy = false; }, 1100); }
  lever.addEventListener('click', () => (state === 'home' ? lift() : lower()));
  lever.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); state === 'home' ? lift() : lower(); } });
  let acc = 0, last = 0;
  addEventListener('wheel', e => {
    if (busy) return;
    const now = performance.now(); if (now - last > 400) acc = 0; last = now;
    acc += e.deltaY;
    if (acc > 80 && state === 'home') { acc = 0; lift(); }
    else if (acc < -80 && state === 'under') { acc = 0; lower(); }
  }, { passive: true });

  // ---- top-right links
  for (const a of document.querySelectorAll('.links a')) a.addEventListener('click', () => {
    const g = a.dataset.go;
    if (g === 'index') return leaveFade('gh-index.html?from=home');
    toast(g === 'about' ? 'The About page is not made yet.' : 'The “Add to the city” form is not made yet.');
  });

  // ---- notice for things that are not built yet
  function toast(msg, link) {
    toastEl.textContent = msg;
    if (link) { const a = document.createElement('a'); a.textContent = link[0]; a.addEventListener('click', link[1]); toastEl.append(a); }
    toastEl.classList.add('show');
    clearTimeout(toastT); toastT = setTimeout(hideToast, link ? 5000 : 2600);
  }
  function hideToast() { toastEl.classList.remove('show'); }

  // ---- arriving back from a section page: start pushed in on that building, then pull back
  setState('home', true);
  const from = new URLSearchParams(location.search).get('from');
  if (from) { try { history.replaceState(null, '', location.pathname); } catch (e) { /* file:// pages may refuse */ } }
  if (from && (A[from] || U[from])) {
    const under = UNDER_KEYS.includes(from);
    if (under) setState('under', true);
    const p = (under ? U : A)[from], bg = under ? bgUnder : bgHome;
    bg.style.transition = 'none'; bg.style.transformOrigin = `${p[0]}px ${p[1]}px`; bg.style.transform = 'scale(2.6)';
    fade.style.transition = 'none'; fade.style.opacity = '1';
    stage.classList.add('arriving'); busy = true;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      bg.style.transition = 'transform .95s cubic-bezier(.2, .7, .25, 1)'; bg.style.transform = under ? 'none' : 'none';
      fade.style.transition = 'opacity .45s ease-out'; fade.style.opacity = '0';
      setTimeout(() => { stage.classList.remove('arriving'); busy = false; }, 700);
    }));
  } else if (from) {
    fade.style.transition = 'none'; fade.style.opacity = '1';
    requestAnimationFrame(() => requestAnimationFrame(() => { fade.style.transition = 'opacity .35s ease-out'; fade.style.opacity = '0'; }));
  }
  // coming back with the browser's Back button: undo the push-in
  addEventListener('pageshow', e => {
    if (!e.persisted) return;
    stage.classList.remove('leaving', 'arriving'); busy = false;
    for (const bg of [bgHome, bgUnder]) { bg.style.transition = 'none'; }
    setState(state, true);
    fade.style.transition = 'none'; fade.style.opacity = '0';
  });
})();
