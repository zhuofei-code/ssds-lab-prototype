// Section pages in the clickable prototype (12-17): wires the top bar, the footer and the Index rows,
// plays the arrival (the header settles after the camera push from the city) and shows a small notice for
// links that are not built yet. The pages themselves are copies of ../nav/gh-*.html made by build_proto.py.
// Phone (≤ 600 px): pages-m.css folds the page into one column; here the header is re-framed on its building,
// a menu button holds About / Index / Add to the city, and "SSDS Lab" goes back to the phone homepage (m.html).
(() => {
  const DEMO = '../../games/decipher-tower/dist/decipher-tower-3d.html';
  const PAGE = { data: 'gh-data.html', people: 'gh-people.html', 'machine room': 'gh-machine.html', events: 'gh-events.html', blogs: 'gh-blogs.html', index: 'gh-index.html' };
  const KEY = { 'gh-events.html': 'events', 'gh-blogs.html': 'blogs', 'gh-data.html': 'data', 'gh-people.html': 'people', 'gh-machine.html': 'hatch', 'gh-index.html': 'index' };
  // where each header's building sits, as a share of the header picture's width (used to crop it on a phone)
  const FOCUS = { 'gh-events.html': 0.68, 'gh-blogs.html': 0.69, 'gh-data.html': 0.55, 'gh-people.html': 0.55, 'gh-machine.html': 0.62, 'gh-index.html': 0.5 };
  const here = location.pathname.split('/').pop();
  const fromCity = ['events', 'blogs', 'data', 'people', 'hatch', 'scrapers', 'pipelines', 'datasets', 'toolkit'];
  const PHONE = matchMedia('(max-width: 600px)'), narrow = () => PHONE.matches;
  const CITY = () => (narrow() ? 'm.html' : 'index.html');

  // ---- header picture: desktop keeps the approved framing; a phone crops it around the building
  const hero = document.querySelector('.hero');
  const H0 = hero && { h: hero.style.height, size: hero.style.backgroundSize, pos: hero.style.backgroundPosition };
  function frame(z) {
    if (!hero) return;
    const [bw, bh] = H0.size.split(' ').map(parseFloat);
    if (!narrow()) {
      hero.style.height = H0.h; hero.style.backgroundPosition = H0.pos;
      hero.style.backgroundSize = `${bw * z}px ${bh * z}px`;
      return;
    }
    // phone: the picture is a band under the top bar (bt = bar height, bandH tall), cropped around the building
    const band = parseFloat(H0.h), vw = hero.clientWidth || innerWidth, bar = document.querySelector('.bar');
    const bt = bar ? bar.offsetHeight : 0, bandH = here === 'gh-index.html' ? 180 : 210;
    const py = H0.pos.split(' ')[1], oy = py && py.endsWith('px') ? parseFloat(py) : (band - bh) / 2;
    const s = Math.max(vw / bw, bandH / band) * z, W = bw * s, Hh = bh * s;
    const x = Math.min(0, Math.max(vw - W, vw / 2 - (FOCUS[here] || 0.5) * W));
    const y = bt + oy * s - bandH * (z - 1) / 2;
    hero.style.height = ''; hero.style.setProperty('--bt', bt + 'px'); hero.style.setProperty('--bh', bandH + 'px');
    hero.style.backgroundSize = `${W}px ${Hh}px`; hero.style.backgroundPosition = `${x}px ${y}px`;
  }
  // fit the 1440 px design to narrower desktop windows; phones get their own layout instead
  const fit = () => { document.body.style.zoom = narrow() ? '' : Math.min(1, innerWidth / 1440); if (hero) hero.style.transition = 'none'; frame(1); };
  addEventListener('resize', fit); fit();

  const fade = document.createElement('div'); fade.className = 'pfade'; document.body.append(fade);
  const toastEl = document.createElement('div'); toastEl.className = 'gtoast'; toastEl.setAttribute('role', 'status'); document.body.append(toastEl);
  let toastT = null;
  function toast(msg, link) {
    toastEl.innerHTML = `<span class="ic">${window.OCT_INFO || ''}</span><span class="tx"></span>`;
    const tx = toastEl.querySelector('.tx'); tx.textContent = msg;
    if (link) { const a = document.createElement('a'); a.textContent = link[0]; a.addEventListener('click', link[1]); tx.append(a); }
    toastEl.classList.add('show'); clearTimeout(toastT); toastT = setTimeout(() => toastEl.classList.remove('show'), link ? 5000 : 2600);
  }
  function go(url) { fade.style.transition = 'opacity .22s ease'; fade.style.opacity = '1'; setTimeout(() => { location.href = url; }, 230); }

  // ---- arrival
  const from = new URLSearchParams(location.search).get('from');
  if (from) { try { history.replaceState(null, '', location.pathname); } catch (e) { /* file:// pages may refuse */ } }
  // remember which plate (or the phone list) this page was opened from, so "SSDS Lab" goes back to that spot
  const store = (k, v) => { try { v ? sessionStorage.setItem(k, v) : sessionStorage.removeItem(k); } catch (e) { /* storage may be off */ } };
  const recall = k => { try { return sessionStorage.getItem(k); } catch (e) { return null; } };
  if (from) store('ssds-back:' + here, fromCity.includes(from) || from === 'list' ? from : '');
  if (from) {
    fade.style.opacity = '1';
    if (hero && fromCity.includes(from)) {          // came from the city: the close-up settles
      frame(1.16);
      requestAnimationFrame(() => requestAnimationFrame(() => {
        hero.style.transition = 'background-size 1s cubic-bezier(.2, .7, .25, 1), background-position 1s cubic-bezier(.2, .7, .25, 1)'; frame(1);
      }));
    }
    requestAnimationFrame(() => requestAnimationFrame(() => { fade.style.transition = 'opacity .45s ease-out'; fade.style.opacity = '0'; }));
  }
  addEventListener('pageshow', e => { if (e.persisted) { fade.style.transition = 'none'; fade.style.opacity = '0'; } });

  function nav(t) {
    t = t.trim().toLowerCase();
    if (PAGE[t]) return PAGE[t] === here ? toast('You are on this page.') : go(PAGE[t] + '?from=page');
    if (t === 'games') return toast('The Games page is not made yet.', ['Play the Decipher Tower demo', () => go(DEMO)]);
    if (t === '?' || t === 'next game') return toast('The vote page for the next game is not made yet.');
    if (t === 'about') return toast('The About page is not made yet.');
    if (t === 'add to the city') return toast('The “Add to the city” form is not made yet.');
    if (t === 'accessibility') return toast('The accessibility statement is not written yet.');
    toast('This link is not built yet.');
  }
  const wire = (el, fn) => { el.style.cursor = 'pointer'; el.setAttribute('tabindex', '0'); el.setAttribute('role', 'link');
    el.addEventListener('click', e => { e.preventDefault(); e.stopPropagation(); fn(); });
    el.addEventListener('keydown', e => { if (e.key === 'Enter') { e.preventDefault(); fn(); } }); };

  // ---- top bar: back to the city, the seven plates, About / Index / Add
  const bar = document.querySelector('.bar');
  const home = document.querySelector('.bar .home');
  if (home) wire(home, () => go(`${CITY()}?from=${recall('ssds-back:' + here) || (KEY[here] && KEY[here] !== 'index' ? KEY[here] : 'page')}`));
  for (const a of document.querySelectorAll('.bar .plates a, .bar .links a, .ghf nav a')) wire(a, () => nav(a.textContent));
  const mark = document.querySelector('.ghf .mk');
  if (mark) wire(mark, () => go(`${CITY()}?from=page`));
  // phone: the three links go into a menu behind a button; the plates scroll sideways (current one in view)
  if (bar) {
    const btn = document.createElement('button'); btn.className = 'mbtn'; btn.setAttribute('aria-label', 'Menu'); btn.setAttribute('aria-expanded', 'false');
    btn.innerHTML = '<i></i><i></i><i></i>';
    const menu = document.createElement('nav'); menu.className = 'mmenu';
    for (const a of bar.querySelectorAll('.links a')) {
      const b = document.createElement('a'); b.textContent = a.textContent; if (a.classList.contains('add')) b.className = 'add';
      wire(b, () => { menu.classList.remove('show'); nav(b.textContent); }); menu.append(b);
    }
    bar.querySelector('.plates').after(btn); bar.append(menu);
    btn.addEventListener('click', e => { e.stopPropagation(); const o = !menu.classList.contains('show'); menu.classList.toggle('show', o); btn.setAttribute('aria-expanded', String(o)); });
    addEventListener('click', e => { if (!e.target.closest('.mmenu, .mbtn')) { menu.classList.remove('show'); btn.setAttribute('aria-expanded', 'false'); } });
    const strip = bar.querySelector('.plates'), on = strip.querySelector('.on');
    const showOn = () => { if (narrow() && on) strip.scrollLeft = on.offsetLeft - (strip.clientWidth - on.offsetWidth) / 2; };
    showOn(); addEventListener('resize', showOn);
  }
  // tabs: wrap them so a phone can scroll them sideways (on a desktop the wrapper has no effect)
  for (const u of document.querySelectorAll('.unav')) {
    const t = document.createElement('div'); t.className = 'tabs';
    u.prepend(t); for (const it of u.querySelectorAll(':scope > .it')) t.append(it);
  }
  // phone: the contribution graph scrolls; start at the latest weeks, as GitHub does
  const showLatest = () => { for (const c of document.querySelectorAll('.Box.cal > div:first-child')) if (narrow()) c.scrollLeft = c.scrollWidth; };
  showLatest(); addEventListener('resize', showLatest);

  // ---- Index: each row opens its section; the tabs filter by section and the search box filters by words
  if (document.querySelector('.tools2')) {
    const rows = [...document.querySelectorAll('.Box-row.ir')];
    for (const r of rows) {
      const lab = r.querySelector('.Label'), t = r.querySelector('.t'); if (!lab) continue;
      r.classList.add('clickrow');
      wire(r, () => (t && t.textContent.startsWith('Decipher Tower, floor 1') ? go(DEMO) : nav(lab.textContent)));
    }
    const box = document.querySelector('.tools2 .input');
    const ph = [...box.childNodes].find(n => n.nodeType === 3 && n.textContent.trim());
    const inp = document.createElement('input');
    inp.type = 'search'; inp.placeholder = ph ? ph.textContent.trim() : 'Search'; inp.setAttribute('aria-label', 'Search the index');
    if (ph) ph.remove();
    box.append(inp);
    const empty = document.createElement('div');
    empty.className = 'Box-row empty'; empty.textContent = 'Nothing matches. Try another word or tab.'; empty.style.display = 'none';
    rows[rows.length - 1].after(empty);
    let tab = 'all';
    const apply = () => {
      const q = inp.value.trim().toLowerCase(); let first = true;
      for (const r of rows) {
        const lab = (r.querySelector('.Label') || {}).textContent || '';
        const ok = (tab === 'all' || lab.trim().toLowerCase() === tab) && (!q || r.textContent.toLowerCase().includes(q));
        r.style.display = ok ? '' : 'none';
        r.classList.toggle('first', ok && first); if (ok) first = false;
      }
      empty.style.display = first ? '' : 'none';
      empty.classList.toggle('first', first);
    };
    inp.addEventListener('input', apply);
    const tabs = [...document.querySelectorAll('.Box-header .st')];
    for (const st of tabs) {
      st.setAttribute('role', 'tab'); st.tabIndex = 0;
      const pick = () => { tabs.forEach(x => x.classList.toggle('on', x === st)); tab = st.firstChild.textContent.trim().toLowerCase(); apply(); };
      st.addEventListener('click', pick);
      st.addEventListener('keydown', e => { if (e.key === 'Enter') pick(); });
    }
  }
  // tabs and everything else are not wired in the concept
  for (const a of document.querySelectorAll('.unav .it')) wire(a, () => toast('The tabs do not switch yet in this concept.'));
  for (const a of document.querySelectorAll('main a:not([href])')) {
    if (a.closest('.clickrow') || a.closest('.unav')) continue;
    wire(a, () => toast('This link is not built yet.'));
  }
})();
