// Canvas textures for the writing surfaces: tablets (code), the speaking stone (output lines with a
// typing animation and a cursor) and the door plaque. All faces are 2:1; UVs follow CONTRACT.md,
// so textures use flipY = false.
import * as THREE from 'three';

const C = {
  tabBg: '#EEEBF3', tabFrame: '#CDC4D9', tabInk: '#3A3150', badge: '#2A2440', badgeRead: '#1F6B70', badgeText: '#F4F2EE',
  stoneBg: '#332E47', stoneFrame: '#4A4462', stoneText: '#EEF1EE', stoneDim: '#A39DBA', stoneErr: '#F5AE9A', cursor: '#A8D5D0',
  plaqueBg: '#ECE8F1', plaqueFrame: '#A79FC6', plaqueInk: '#3D3348', plaqueRes: '#5F5366', plaqueOk: '#1F6B70',
};

export function fontStack(family) {
  return `"${family}", ui-monospace, Menlo, Consolas, "PingFang SC", "Noto Sans SC", "Microsoft YaHei", sans-serif`;
}

class FaceTex {
  constructor(renderer, w = 1024, h = 512) {
    this.cv = document.createElement('canvas'); this.cv.width = w; this.cv.height = h;
    this.g = this.cv.getContext('2d');
    this.tex = new THREE.CanvasTexture(this.cv);
    this.tex.colorSpace = THREE.SRGBColorSpace;
    this.tex.flipY = false;
    this.tex.anisotropy = Math.min(16, renderer.capabilities.getMaxAnisotropy());
    this.tex.minFilter = THREE.LinearMipmapLinearFilter; this.tex.magFilter = THREE.LinearFilter;
    this.w = w; this.h = h;
  }
  commit() { this.tex.needsUpdate = true; }
  material() {
    return new THREE.MeshBasicMaterial({ map: this.tex, toneMapped: false, polygonOffset: true, polygonOffsetFactor: -1, polygonOffsetUnits: -2, side: THREE.FrontSide });
  }
  dispose() { this.tex.dispose(); }
}

function roundRect(g, x, y, w, h, r) {
  g.beginPath(); g.moveTo(x + r, y); g.arcTo(x + w, y, x + w, y + h, r); g.arcTo(x + w, y + h, x, y + h, r);
  g.arcTo(x, y + h, x, y, r); g.arcTo(x, y, x + w, y, r); g.closePath();
}

export class TabletFace extends FaceTex {
  constructor(renderer, n, family) { super(renderer); this.n = n; this.family = family; this.code = ''; this.read = false; }
  set({ code, read } = {}) { if (code != null) this.code = String(code); if (read != null) this.read = !!read; this.draw(); }
  draw() {
    const g = this.g, W = this.w, H = this.h;
    g.clearRect(0, 0, W, H);
    g.fillStyle = C.tabBg; g.fillRect(0, 0, W, H);
    g.strokeStyle = C.tabFrame; g.lineWidth = 10; roundRect(g, 14, 14, W - 28, H - 28, 18); g.stroke();
    // number badge (filled teal once read)
    g.fillStyle = this.read ? C.badgeRead : C.badge;
    g.beginPath(); g.arc(70, 70, 38, 0, Math.PI * 2); g.fill();
    g.fillStyle = C.badgeText; g.font = `600 44px ${fontStack(this.family)}`; g.textAlign = 'center'; g.textBaseline = 'middle';
    g.fillText(String(this.n), 70, 72);
    // code, auto-fit
    const lines = this.code.split('\n');
    g.font = `500 100px ${fontStack(this.family)}`;
    const maxW = Math.max(1, ...lines.map(l => g.measureText(l).width));
    const fs = Math.min(132, 100 * (W * 0.74) / maxW, (H * 0.62) / (lines.length * 1.3));
    g.font = `500 ${fs.toFixed(1)}px ${fontStack(this.family)}`;
    const lh = fs * 1.3, bw = maxW * fs / 100, x0 = Math.max(118, (W - bw) / 2 + 20);
    const y0 = H / 2 - (lines.length - 1) * lh / 2 + 4;
    g.fillStyle = C.tabInk; g.textAlign = 'left'; g.textBaseline = 'middle';
    lines.forEach((l, i) => g.fillText(l, x0, y0 + i * lh));
    this.commit();
  }
}

export class PlaqueFace extends FaceTex {
  constructor(renderer, family) { super(renderer); this.family = family; this.value = null; this.ok = false; }
  set({ value, ok } = {}) { this.value = value; this.ok = !!ok; this.draw(); }
  draw() {
    const g = this.g, W = this.w, H = this.h, f = fontStack(this.family);
    g.clearRect(0, 0, W, H);
    g.fillStyle = C.plaqueBg; g.fillRect(0, 0, W, H);
    g.strokeStyle = C.plaqueFrame; g.lineWidth = 14; roundRect(g, 18, 18, W - 36, H - 36, 20); g.stroke();
    let v = this.value == null || this.value === '' ? '?' : String(this.value);
    if (v.length > 12) v = v.slice(0, 11) + '…';
    const l1 = 'print(door)', l2 = '→ ' + v;
    g.textAlign = 'center'; g.textBaseline = 'middle';
    g.font = `500 100px ${f}`;
    const fit = Math.min(1, (W * 0.8) / Math.max(g.measureText(l1).width, g.measureText(l2).width));
    const fs = Math.min(112, 100 * fit);
    g.font = `500 ${fs.toFixed(1)}px ${f}`; g.fillStyle = C.plaqueInk; g.fillText(l1, W / 2, H * 0.36);
    g.font = `700 ${fs.toFixed(1)}px ${f}`; g.fillStyle = this.ok ? C.plaqueOk : C.plaqueRes; g.fillText(l2, W / 2, H * 0.66);
    this.commit();
  }
}

/** The stone's slate: last <= 6 lines, typing animation, blinking cursor. */
export class StoneFace extends FaceTex {
  constructor(renderer, family) {
    super(renderer); this.family = family;
    this.lines = []; this.shown = 0; this.total = 0; this.step = 0.02; this.acc = 0; this.blink = 0; this.cursorOn = true;
    this.fs = 46; this.lh = this.fs * 1.42; this.padX = 52; this.padY = 40; this.large = false;
  }
  /** phones: bigger type and fewer lines (the panel repeats the full output) */
  setLarge(on) { on = !!on; if (on === this.large) return; this.large = on; this.tier = null; this.draw(); }
  /** lines: [{t, cls}] ; instant: no typing */
  set(lines, instant) {
    this.lines = (lines || []).map(l => ({ t: String(l.t == null ? '' : l.t), cls: l.cls || '' }));
    this.total = this.lines.reduce((a, l) => a + [...l.t].length, 0);
    this.step = Math.max(6, Math.min(32, 900 / Math.max(1, this.total))) / 1000;
    this.shown = instant ? this.total : 0; this.acc = 0; this.blink = 0; this.cursorOn = true; this.tier = null;
    this.draw();
  }
  get typing() { return this.shown < this.total; }
  /** advance the animation; returns true if the texture changed */
  update(dt) {
    let changed = false;
    if (this.typing) {
      this.acc += dt;
      const n = Math.floor(this.acc / this.step);
      if (n > 0) { this.acc -= n * this.step; this.shown = Math.min(this.total, this.shown + n); changed = true; }
    } else {
      this.blink += dt;
      const on = (this.blink % 1.0) < 0.55;
      if (on !== this.cursorOn) { this.cursorOn = on; changed = true; }
    }
    if (changed) this.draw();
    return changed;
  }
  wrap(text, maxW) {
    const g = this.g, out = [];
    let cur = '';
    for (const ch of [...text]) {
      if (g.measureText(cur + ch).width > maxW && cur) {
        const sp = cur.lastIndexOf(' ');
        if (sp > cur.length * 0.55) { out.push(cur.slice(0, sp)); cur = cur.slice(sp + 1) + ch; }
        else { out.push(cur); cur = ch; }
      } else cur += ch;
    }
    out.push(cur);
    return out;
  }
  /** visual lines (wrapped at the current font) for the first n characters, with the cursor marked */
  layout(n, maxW) {
    const vis = [];
    let left = n;
    for (const l of this.lines) {
      if (left <= 0) break;
      const chars = [...l.t], part = chars.slice(0, left).join('');
      left -= chars.length;
      for (const v of this.wrap(part, maxW)) vis.push({ t: v, cls: l.cls });
    }
    if (n >= this.total) vis.push({ t: '', cls: '', cursor: true });
    else if (vis.length) vis[vis.length - 1].cursor = true;
    return vis;
  }
  draw() {
    const g = this.g, W = this.w, H = this.h, f = fontStack(this.family);
    g.clearRect(0, 0, W, H);
    g.fillStyle = C.stoneBg; g.fillRect(0, 0, W, H);
    g.strokeStyle = C.stoneFrame; g.lineWidth = 12; roundRect(g, 10, 10, W - 20, H - 20, 16); g.stroke();
    const maxW = W - this.padX * 2;
    // fix 12-16 (art review 10, QA-11): short output is set big and from the top, so the slate does not look empty;
    // long output keeps the small size and scrolls from the bottom. The size is chosen from the whole text, so it
    // does not jump while the text is being typed. Phones (large) use bigger sizes and show fewer lines.
    const tiers = this.large ? [{ fs: 76, max: 3, top: true }, { fs: 64, max: 4 }] : [{ fs: 64, max: 3, top: true }, { fs: 46, max: 6 }];
    if (!this.tier) { g.font = `500 ${tiers[0].fs}px ${f}`; this.tier = this.layout(this.total, maxW).length <= tiers[0].max ? tiers[0] : tiers[1]; }
    const tier = this.tier;
    const fs = tier.fs, lh = fs * 1.42;
    this.fs = fs; this.lh = lh;
    g.font = `500 ${fs}px ${f}`;
    const done = !this.typing;
    const show = this.layout(this.shown, maxW).slice(-tier.max);
    const yb = H - this.padY - lh / 2;
    g.textAlign = 'left'; g.textBaseline = 'middle';
    show.forEach((l, i) => {
      const y = tier.top ? this.padY + lh / 2 + i * lh : yb - (show.length - 1 - i) * lh;
      g.fillStyle = l.cls === 'err' ? C.stoneErr : l.cls === 'dim' ? C.stoneDim : C.stoneText;
      g.fillText(l.t, this.padX, y);
      if (l.cursor && (this.cursorOn || !done)) {
        const x = this.padX + g.measureText(l.t).width + 4;
        g.fillStyle = C.cursor; g.fillRect(x, y - fs * 0.55, fs * 0.34, fs * 1.1);
      }
    });
    this.commit();
  }
}
