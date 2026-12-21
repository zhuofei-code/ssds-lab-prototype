// Clickable homepage prototype (12-17). Everything is placed in the 1440 x 900 design space; the stage is scaled to fit.
// Hover a plate: its card opens. Click a plate: the camera pushes in and the section page opens.
// "Machine room" plate, the lever, or scrolling down: the block lifts and shows the machine room underneath.
// Turning (12-17 evening): drag the city sideways (or the dial bottom left, the arrow keys, a sideways trackpad swipe) and the
// camera goes round the block, from ROT.az0 to ROT.az0 + (ROT.n - 1) * ROT.step degrees (0 = the approved view). The pictures
// are rendered frames (../renders/rot/): while the city turns, each frame holds and the next fades in over the middle of the
// step; when it stops it settles on the nearest frame and shows that frame at full size. The plates and the "?" button
// follow each frame's anchors.
(() => {
  const W = 1440, H = 900;
  const DEMO = window.SSDS.DEMO;
  const $ = id => document.getElementById(id);
  const stage = $('stage'), bgHome = $('bgHome'), bgUnder = $('bgUnder'), card = $('card'), leader = $('leader');
  const lever = $('lever'), fade = $('fade'), toastEl = $('toast'), spot = $('spot');
  const canvas = $('cityCanvas'), ctx = canvas.getContext('2d'), track = $('track'), rail = $('rail'), knob = $('tknob');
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

  // ---- the angle and what follows it
  const N = ROT.n, AZ0 = ROT.az0, STEP = ROT.step, AZ1 = AZ0 + (N - 1) * STEP;
  const FRONT = Math.round(-AZ0 / STEP);                // frame of the approved view (0 degrees)
  const PX_PER_DEG = 11;                                // stage px of drag for one degree
  const clampAz = a => Math.min(AZ1, Math.max(AZ0, a));
  const snapAz = a => AZ0 + Math.round((a - AZ0) / STEP) * STEP;
  let az = 0, turning = false, raf = 0;
  const fi = () => (az - AZ0) / STEP;                   // frame position, 0 ... N - 1
  const cur = {};                                       // plate anchors at the current angle
  let talks = ROT.talks[FRONT];                         // the TALKS screen's box at the current angle
  // between two frames the picture holds one frame and fades to the next only in the middle of the step (a soft flipbook):
  // a long cross-fade showed the lettering of the signs twice. The plates move with the picture, by the same amount.
  const blend = t => { const u = Math.min(1, Math.max(0, (t - .3) / .4)); return u * u * (3 - 2 * u); };
  function anchorsAt(f) {
    const i = Math.min(N - 2, Math.max(0, Math.floor(f))), t = blend(f - i), a = ROT.anchors[i], b = ROT.anchors[i + 1];
    for (const k in a) cur[k] = [a[k][0] + (b[k][0] - a[k][0]) * t, a[k][1] + (b[k][1] - a[k][1]) * t];
    talks = ROT.talks[i].map((v, j) => v + (ROT.talks[i + 1][j] - v) * t);
  }
  const SPOT_OFF = [parseFloat(spot.style.left) - A.nextgame[0], parseFloat(spot.style.top) - A.nextgame[1]];

  // ---- the pictures: small ones (drag/) for turning, all loaded after the page; full-size ones (full/) when it stops
  const pic = i => `f${String(i).padStart(2, '0')}.jpg?v=${ROT.v}`;
  const dragPic = new Array(N).fill(null), fullPic = new Map(), fullWant = new Set();
  let shownBg = FRONT;                                  // the frame the background picture shows at full size
  function loadPic(url) {
    return new Promise((res, rej) => {
      const im = new Image();
      im.onload = () => {
        if (window.createImageBitmap) createImageBitmap(im).then(res, () => res(im));
        else (im.decode ? im.decode() : Promise.resolve()).then(() => res(im), () => res(im));
      };
      im.onerror = rej;
      im.src = url;
    });
  }
  function loadDragSet() {                              // nearest the current angle first, two at a time
    const order = [...Array(N).keys()].sort((a, b) => Math.abs(a - fi()) - Math.abs(b - fi()));
    const next = () => {
      const i = order.shift();
      if (i === undefined) return;
      loadPic(ROT.base + 'drag/' + pic(i)).then(p => { dragPic[i] = p; if (turning) draw(); }, () => {}).then(next);
    };
    next(); next();
  }
  function wantFull(i) {
    if (fullPic.has(i) || fullWant.has(i)) return;
    fullWant.add(i);
    loadPic(ROT.base + 'full/' + pic(i)).then(p => {
      fullPic.set(i, p);
      for (const k of [...fullPic.keys()]) {            // keep the three most recent
        if (fullPic.size <= 3) break;
        if (k !== i) { const old = fullPic.get(k); fullPic.delete(k); if (old.close) old.close(); }
      }
      if (!turning && Math.abs(fi() - i) < 1e-3) draw();
    }, () => {}).then(() => fullWant.delete(i));
  }
  function nearestDrag(i) {
    for (let d = 1; d < N; d++) { if (dragPic[i - d]) return dragPic[i - d]; if (dragPic[i + d]) return dragPic[i + d]; }
    return null;
  }
  function draw() {
    const f = fi(), i = Math.min(N - 1, Math.floor(f + 1e-6)), t = f - i, cw = canvas.width, ch = canvas.height;
    if (!turning && t < 1e-3) {                         // at rest on a frame: its full-size picture
      if (i === shownBg) { canvas.classList.remove('on'); return; }
      const p = fullPic.get(i);
      if (p) { fullPic.delete(i); fullPic.set(i, p); ctx.globalAlpha = 1; ctx.drawImage(p, 0, 0, cw, ch); canvas.classList.add('on'); return; }
      wantFull(i);
    }
    const a = dragPic[i] || nearestDrag(i), k = blend(t);
    if (!a) return;                                     // nothing loaded yet: the background picture stays
    ctx.globalAlpha = 1; ctx.drawImage(a, 0, 0, cw, ch);
    const b = k > 1e-3 && dragPic[i + 1];
    if (b) { ctx.globalAlpha = k; ctx.drawImage(b, 0, 0, cw, ch); ctx.globalAlpha = 1; }
    canvas.classList.add('on');
  }

  // ---- plates
  function place(s, layer) {
    const p = (layer === 'under' ? U : cur)[s.dataset.k];
    s.style.left = p[0] + 'px'; s.style.top = (p[1] + 4) + 'px';
  }
  function update() {
    anchorsAt(fi());
    if (state === 'home') for (const s of signs) if (s.dataset.layer === 'home') place(s, 'home');
    spot.style.left = (cur.nextgame[0] + SPOT_OFF[0]) + 'px'; spot.style.top = (cur.nextgame[1] + SPOT_OFF[1]) + 'px';
    knob.style.left = (100 * (AZ1 - az) / (AZ1 - AZ0)) + '%';
    const r = Math.round(az);
    track.setAttribute('aria-valuenow', String(-r));
    track.setAttribute('aria-valuetext', r === 0 ? 'front view' : `seen from ${Math.abs(r)} degrees ${r < 0 ? 'left' : 'right'}`);
    draw();
  }

  function rectOf(el) {          // element box in stage coordinates
    const s = stage.getBoundingClientRect(), b = el.getBoundingClientRect();
    return { l: (b.left - s.left) / scale, t: (b.top - s.top) / scale, r: (b.right - s.left) / scale, b: (b.bottom - s.top) / scale };
  }

  // what a card must not cover: the other plates, the "?" sign, the title, the links, the lever and the dial (and `extra` boxes)
  function obstacles(el, extra) {
    const obst = [...(extra || [])];
    for (const s of signs) if (!s.classList.contains('gone')) { const p = s.querySelector('.plate'); if (p !== el) obst.push(rectOf(p)); }
    if (!spot.classList.contains('gone') && spot !== el) obst.push(rectOf(spot));
    for (const q of ['.mark', '.links', '#lever', '#turn']) obst.push(rectOf(document.querySelector(q)));
    return obst;
  }
  const hits = (obst, x, y, cw, ch) => obst.some(o => x < o.r + 6 && x + cw > o.l - 6 && y < o.b + 6 && y + ch > o.t - 6);

  // put the card beside its plate where it covers none of the obstacles
  function placeCard(r, cw, ch, el, extra) {
    const obst = obstacles(el, extra);
    const pref = (r.l + r.r) / 2 < 860 ? 'R' : 'L', y0 = r.t - 46;
    let best = null, cost = Infinity;
    for (const side of ['R', 'L']) for (const dx of [0, 60, 120, 180]) {        // beside the plate, a little further out if needed
      const x = side === 'R' ? r.r + 46 + dx : r.l - 46 - cw - dx;
      if (x < 16 || x + cw > W - 16) continue;
      for (let y = 104; y <= H - ch - 28; y += 6) {                              // nearest free height
        const c = Math.abs(y - y0) + 1.5 * dx + (side === pref ? 0 : 80);
        if (c < cost && !hits(obst, x, y, cw, ch)) { best = [x, y]; cost = c; }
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
    if (k === 'events' && state === 'home' && Math.abs(az) > 1e-3) {
      // turned: right of the TALKS screen as in the approved still if that place is free, else beside the plate, off the screen
      const fx = talks[2] + f[0] - ROT.talks[FRONT][2], fy = f[1];
      if (fx >= 16 && fx + cw <= W - 16 && !hits(obstacles(el), fx, fy, cw, ch)) { x = fx; y = fy; }
      else [x, y] = placeCard(r, cw, ch, el, [{ l: talks[0], t: talks[1], r: talks[2], b: talks[3] }]);
    } else if (f) { x = f[0]; y = f[1]; }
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

  const canShow = () => !busy && !turning;
  for (const s of signs) {
    const k = s.dataset.k, plate = s.querySelector('.plate');
    s.addEventListener('mouseenter', () => { if (canShow()) showCard(k, plate); });
    s.addEventListener('mouseleave', hideSoon);
    s.addEventListener('focus', () => { if (canShow()) showCard(k, plate); });
    s.addEventListener('blur', hideSoon);
    s.addEventListener('click', () => act(k));
    s.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); act(k); } });
  }
  spot.addEventListener('mouseenter', () => { if (canShow()) showCard('nextgame', spot); });
  spot.addEventListener('mouseleave', hideSoon);
  spot.addEventListener('focus', () => { if (canShow()) showCard('nextgame', spot); });
  spot.addEventListener('click', () => act('nextgame'));
  card.addEventListener('click', e => { const a = e.target.closest('a[data-go]'); if (a) act(a.dataset.k, a.dataset.go); });

  // ---- turning
  function setTurning(on) { turning = on; stage.classList.toggle('turning', on); }
  function rest() { setTurning(false); update(); }
  function turnTo(target, done) {
    cancelAnimationFrame(raf);
    target = clampAz(target);
    const a0 = az, d = target - a0;
    if (Math.abs(d) < 1e-3) { az = target; rest(); if (done) done(); return; }
    const dur = Math.min(560, 160 + Math.abs(d) * 13), t0 = performance.now();
    setTurning(true);
    const tick = now => {
      const u = Math.min(1, (now - t0) / dur), e = u < .5 ? 2 * u * u : 1 - Math.pow(-2 * u + 2, 2) / 2;
      az = a0 + d * e; update();
      if (u < 1) raf = requestAnimationFrame(tick);
      else { az = target; rest(); if (done) done(); }
    };
    raf = requestAnimationFrame(tick);
  }
  const settle = () => turnTo(snapAz(az));
  function coast(v) {                                   // after a flick: keep turning, slowing down, then settle on a frame
    cancelAnimationFrame(raf);
    if (Math.abs(v) < .004) return settle();
    let last = performance.now();
    const tick = now => {
      const dt = Math.min(34, now - last); last = now;
      az += v * dt; v *= Math.pow(.88, dt / 16.7);
      if (az <= AZ0 || az >= AZ1) { az = clampAz(az); v = 0; }
      update();
      if (Math.abs(v) > .004) raf = requestAnimationFrame(tick); else settle();
    };
    raf = requestAnimationFrame(tick);
  }

  // drag the city: right pushes it right (the camera goes left round the block)
  const NO_DRAG = '.sign, .card, .lever, .links, .spot, .turn, .toast';
  let grab = null;
  stage.addEventListener('pointerdown', e => {
    if (busy || state !== 'home' || e.button !== 0 || e.target.closest(NO_DRAG)) return;
    grab = { id: e.pointerId, x: e.clientX, az, moved: false, hist: [[performance.now(), az]] };
  });
  stage.addEventListener('pointermove', e => {
    if (!grab || e.pointerId !== grab.id) return;
    const dx = (e.clientX - grab.x) / scale;
    if (!grab.moved) {
      if (Math.abs(dx) < 4) return;
      grab.moved = true; cancelAnimationFrame(raf); hideCard(); setTurning(true); stage.classList.add('grabbing');
      try { stage.setPointerCapture(e.pointerId); } catch (err) { /* turning still works without it */ }
    }
    az = clampAz(grab.az - dx / PX_PER_DEG);
    const now = performance.now();
    grab.hist.push([now, az]);
    while (grab.hist.length > 2 && now - grab.hist[0][0] > 90) grab.hist.shift();
    update();
  });
  function endGrab(e) {
    if (!grab || e.pointerId !== grab.id) return;
    const g = grab; grab = null; stage.classList.remove('grabbing');
    if (!g.moved) return;
    const [t0, a0] = g.hist[0], [t1, a1] = g.hist[g.hist.length - 1];
    coast(performance.now() - t1 < 60 && t1 - t0 > 8 ? (a1 - a0) / (t1 - t0) : 0);
  }
  stage.addEventListener('pointerup', endGrab);
  stage.addEventListener('pointercancel', endGrab);

  // the dial: click a place on it, or drag its knob (left end = AZ1, right end = AZ0, so the knob moves with the city)
  track.addEventListener('pointerdown', e => {
    if (busy || state !== 'home' || e.button !== 0) return;
    e.preventDefault(); hideCard();
    const at = x => { const r = rail.getBoundingClientRect(); return clampAz(AZ1 - (x - r.left) / r.width * (AZ1 - AZ0)); };
    try { track.setPointerCapture(e.pointerId); } catch (err) { /* fine without */ }
    turnTo(snapAz(at(e.clientX)));
    let moved = false;
    const move = ev => {
      if (!moved && Math.abs(ev.clientX - e.clientX) < 3) return;
      moved = true; cancelAnimationFrame(raf); setTurning(true); az = at(ev.clientX); update();
    };
    const up = () => {
      track.removeEventListener('pointermove', move); track.removeEventListener('pointerup', up); track.removeEventListener('pointercancel', up);
      if (moved) settle();
    };
    track.addEventListener('pointermove', move); track.addEventListener('pointerup', up); track.addEventListener('pointercancel', up);
  });

  // arrow keys: one frame (Shift: four); left turns the city left, like dragging it left
  addEventListener('keydown', e => {
    if ((e.key !== 'ArrowLeft' && e.key !== 'ArrowRight') || e.metaKey || e.altKey || e.ctrlKey || busy || state !== 'home') return;
    e.preventDefault(); hideCard();
    turnTo(snapAz(az) + (e.key === 'ArrowLeft' ? 1 : -1) * STEP * (e.shiftKey ? 4 : 1));
  });

  // a sideways swipe on a trackpad turns the city (and does not go back a page)
  let wheelT = null;
  addEventListener('wheel', e => {
    if (Math.abs(e.deltaX) <= Math.abs(e.deltaY)) return;
    e.preventDefault();
    if (busy || state !== 'home') return;
    cancelAnimationFrame(raf); hideCard(); setTurning(true);
    az = clampAz(az + e.deltaX / PX_PER_DEG);
    update();
    clearTimeout(wheelT); wheelT = setTimeout(settle, 160);
  }, { passive: false });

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

  // camera push toward the plate's building, then open the page (the angle is kept for the way back)
  function leave(k, url) {
    busy = true; hideCard(); hideToast();
    if (turning) { cancelAnimationFrame(raf); az = snapAz(az); rest(); }
    try { sessionStorage.setItem('ssdsAz', String(state === 'under' ? 0 : az)); } catch (e) { /* storage may be off */ }
    const under = state === 'under', p = (under ? U : cur)[k] || [W / 2, H / 2], bg = under ? bgUnder : bgHome;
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

  // ---- lift the block / put it back (the machine room is drawn from the front, so the city turns back first)
  function setState(st, instant) {
    state = st;
    const up = st === 'under';
    stage.classList.toggle('lifted', up);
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
  function lift() {
    if (busy || state === 'under') return;
    hideCard(); hideToast(); busy = true;
    turnTo(0, () => { setState('under'); setTimeout(() => { busy = false; }, 1100); });
  }
  function lower() { if (busy || state === 'home') return; hideCard(); hideToast(); busy = true; setState('home'); setTimeout(() => { busy = false; }, 1100); }
  lever.addEventListener('click', () => (state === 'home' ? lift() : lower()));
  lever.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); state === 'home' ? lift() : lower(); } });
  let acc = 0, last = 0;
  addEventListener('wheel', e => {
    if (busy || Math.abs(e.deltaX) > Math.abs(e.deltaY)) return;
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

  // ---- start: at the front view, or back at the angle the visitor left from
  const from = new URLSearchParams(location.search).get('from');
  if (from && A[from]) {
    let saved = 0;
    try { saved = parseFloat(sessionStorage.getItem('ssdsAz')) || 0; } catch (e) { /* storage may be off */ }
    az = clampAz(snapAz(saved));
    if (Math.abs(az) > 1e-3) { shownBg = Math.round(fi()); bgHome.style.backgroundImage = `url('${ROT.base}full/${pic(shownBg)}')`; }
  }
  anchorsAt(fi());
  setState('home', true);
  update();
  addEventListener('load', loadDragSet);

  // ---- arriving back from a section page: start pushed in on that building, then pull back
  if (from) { try { history.replaceState(null, '', location.pathname); } catch (e) { /* file:// pages may refuse */ } }
  if (from && (A[from] || U[from])) {
    const under = UNDER_KEYS.includes(from);
    if (under) setState('under', true);
    const p = (under ? U : cur)[from], bg = under ? bgUnder : bgHome;
    bg.style.transition = 'none'; bg.style.transformOrigin = `${p[0]}px ${p[1]}px`; bg.style.transform = 'scale(2.6)';
    fade.style.transition = 'none'; fade.style.opacity = '1';
    stage.classList.add('arriving'); busy = true;
    requestAnimationFrame(() => requestAnimationFrame(() => {
      bg.style.transition = 'transform .95s cubic-bezier(.2, .7, .25, 1)'; bg.style.transform = 'none';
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
