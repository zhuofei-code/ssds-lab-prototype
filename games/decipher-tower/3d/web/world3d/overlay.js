// DOM overlay: number badges above the tablets and the hover label. Positioned each rendered frame.
const CSS = `
.w3-wrap{position:absolute;inset:0;overflow:hidden;touch-action:none;-webkit-user-select:none;user-select:none;-webkit-tap-highlight-color:transparent}
.w3-canvas{position:absolute;left:0;top:0;width:100%;height:100%;display:block;outline:none}
.w3-ov{position:absolute;inset:0;pointer-events:none;z-index:2;overflow:hidden}
.w3-badge{position:absolute;left:0;top:0;width:26px;height:26px;margin:-30px 0 0 -13px;border-radius:50%;background:#2A2440;color:#F4F2EE;
 font:600 13px/26px var(--w3-mono),ui-monospace,Menlo,monospace;text-align:center;box-shadow:0 0 0 2px #F4F2EE,0 2px 7px rgba(42,36,64,.28);
 will-change:transform;transition:background .3s,opacity .2s}
.w3-badge.read{background:#1F6B70}
.w3-ov.small .w3-badge{width:22px;height:22px;margin:-26px 0 0 -11px;font-size:12px;line-height:22px}
.w3-badge.off{opacity:0}
.w3-label{position:absolute;left:0;top:0;padding:4px 11px;border-radius:99px;background:rgba(42,36,64,.92);color:#F4F2EE;
 font:500 13px/1.35 -apple-system,BlinkMacSystemFont,"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;white-space:nowrap;opacity:0;
 transition:opacity .15s;will-change:transform}
.w3-label.on{opacity:1}
`;

let cssRefs = 0, cssEl = null;
export function injectCSS() {
  if (!cssEl) { cssEl = document.createElement('style'); cssEl.dataset.w3 = '1'; cssEl.textContent = CSS; document.head.appendChild(cssEl); }
  cssRefs++;
}
export function releaseCSS() { if (--cssRefs <= 0 && cssEl) { cssEl.remove(); cssEl = null; cssRefs = 0; } }

export class Overlay {
  constructor(wrap, family) {
    this.el = document.createElement('div'); this.el.className = 'w3-ov';
    this.el.style.setProperty('--w3-mono', `"${family}"`);
    wrap.appendChild(this.el);
    this.badges = {};
    for (let n = 1; n <= 5; n++) {
      const b = document.createElement('div'); b.className = 'w3-badge'; b.textContent = String(n); b.setAttribute('aria-hidden', 'true');
      this.el.appendChild(b); this.badges['T' + n] = b;
    }
    this.label = document.createElement('div'); this.label.className = 'w3-label'; this.label.setAttribute('aria-hidden', 'true');
    this.el.appendChild(this.label);
    this.labelKey = null;
  }
  setRead(key, read) { const b = this.badges[key]; if (b) b.classList.toggle('read', !!read); }
  placeBadge(key, p) {
    const b = this.badges[key]; if (!b) return;
    if (!p) { b.classList.add('off'); return; }
    b.classList.remove('off'); b.style.transform = `translate3d(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px,0)`;
  }
  showLabel(key, text, p) {
    if (!key || !p) { this.label.classList.remove('on'); this.labelKey = null; return; }
    if (this.label.textContent !== text) this.label.textContent = text;
    this.labelKey = key;
    this.label.classList.add('on');
    // p.below: the label hangs under its anchor (tablets), otherwise it sits above it
    this.label.style.transform = `translate3d(${p.x.toFixed(1)}px,${p.y.toFixed(1)}px,0) translate(-50%,${p.below ? '8px' : '-100%'})`;
  }
  dispose() { this.el.remove(); }
}
