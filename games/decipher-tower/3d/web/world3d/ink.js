// Render pipeline: prepass (view normals + marker alpha + float depth), optional highlight mask,
// main colour pass (MSAA, linear half-float), then one full-screen pass that draws the ink lines,
// the hover/selection outline and converts to sRGB for the canvas.
//
// Layers
//   0  inked geometry (near)          -> prepass alpha 1.0
//   4  inked geometry, light ink (Far, Upper) -> prepass alpha 0.8
//   1  clouds: occlude ink, no ink of their own -> prepass alpha 0.5
//   2  overlays without ink (rings, pools, markers): main pass only
//   3  temporary: highlight mask
import * as THREE from 'three';
import { FullScreenQuad } from 'three/addons/postprocessing/Pass.js';
import { addCut } from './toon.js';

export const L = { INK: 0, CLOUD: 1, OVERLAY: 2, MASK: 3, FAR: 4 };

const lin3 = h => { const c = new THREE.Color(h); return new THREE.Vector3(c.r, c.g, c.b); };

export class Post {
  constructor(renderer) {
    this.renderer = renderer;
    const opt = { type: THREE.HalfFloatType, depthBuffer: true };
    this.main = new THREE.WebGLRenderTarget(4, 4, { ...opt, samples: 4 });
    this.pre = new THREE.WebGLRenderTarget(4, 4, { type: THREE.HalfFloatType, depthTexture: new THREE.DepthTexture(4, 4, THREE.FloatType) });
    this.pre.depthTexture.minFilter = this.pre.depthTexture.magFilter = THREE.NearestFilter;
    this.pre.texture.minFilter = this.pre.texture.magFilter = THREE.NearestFilter;
    this.mask = new THREE.WebGLRenderTarget(4, 4, { depthBuffer: false });
    this.matNear = addCut(new THREE.MeshNormalMaterial({ side: THREE.DoubleSide, blending: THREE.NoBlending, opacity: 1.0 }));
    // Far/Upper: light ink, and none at all where the haze has faded the surface into the sky (no ghost outlines, fix 12-16)
    this.matFar = addCut(new THREE.MeshNormalMaterial({ side: THREE.DoubleSide, blending: THREE.NoBlending, opacity: 0.8 }), { hazeInk: 0.6 });
    this.matCloud = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(.5, .5, 1, THREE.LinearSRGBColorSpace), blending: THREE.NoBlending, opacity: 0.5, side: THREE.DoubleSide });
    this.matSel = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(1, 0, 0, THREE.LinearSRGBColorSpace), blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, side: THREE.DoubleSide });
    this.matHov = new THREE.MeshBasicMaterial({ color: new THREE.Color().setRGB(0, 1, 0, THREE.LinearSRGBColorSpace), blending: THREE.AdditiveBlending, depthTest: false, depthWrite: false, side: THREE.DoubleSide });
    this.params = {
      line: 1.0,              // sample offset in CSS px (scaled by DPR)
      inkNear: '#2A2440', inkFar: '#8A87A6',
      fadeStart: 1.05, fadeEnd: 2.2,     // x default camera distance: ink fades between these
      depthThr: 0.05, depthThrK: 0.0035, // depth Laplacian threshold in metres: thr = depthThr + d * depthThrK
      creaseLo: 0.22, creaseHi: 0.42,
    };
    this.quad = new FullScreenQuad(new THREE.ShaderMaterial({
      uniforms: {
        tColor: { value: this.main.texture }, tNormal: { value: this.pre.texture }, tDepth: { value: this.pre.depthTexture },
        tMask: { value: this.mask.texture }, hasMask: { value: 0 },
        texel: { value: new THREE.Vector2(1 / 4, 1 / 4) }, dpr: { value: 1 },
        near: { value: 1 }, far: { value: 1000 },
        inkNear: { value: lin3(this.params.inkNear) }, inkFar: { value: lin3(this.params.inkFar) },
        fade: { value: new THREE.Vector2(100, 200) },
        thr: { value: new THREE.Vector2(this.params.depthThr, this.params.depthThrK) },
        crease: { value: new THREE.Vector2(this.params.creaseLo, this.params.creaseHi) },
        lineW: { value: 1 },
        selCol: { value: lin3('#2F8F8C') }, hovCol: { value: lin3('#6FC3BD') }, tintCol: { value: lin3('#A8D5D0') },
      },
      vertexShader: 'varying vec2 vUv; void main(){ vUv = uv; gl_Position = vec4(position.xy, 0.0, 1.0); }',
      fragmentShader: /* glsl */`
        precision highp float;
        uniform sampler2D tColor, tNormal, tMask; uniform highp sampler2D tDepth;
        uniform float hasMask, dpr, near, far, lineW;
        uniform vec2 texel, fade, thr, crease;
        uniform vec3 inkNear, inkFar, selCol, hovCol, tintCol;
        varying vec2 vUv;
        float D(vec2 a){ float z = texture2D(tDepth, a).r; return near * far / (far - z * (far - near)); }
        vec3 toSRGB(vec3 c){ c = max(c, 0.0); return mix(c * 12.92, 1.055 * pow(c, vec3(1.0/2.4)) - 0.055, step(0.0031308, c)); }
        float creaseAt(vec4 nb, vec3 n0){ return smoothstep(crease.x, crease.y, 1.0 - dot(nb.rgb * 2.0 - 1.0, n0)); }
        void main(){
          vec3 col = texture2D(tColor, vUv).rgb;
          vec4 c0 = texture2D(tNormal, vUv);
          float e = 0.0;
          // line width in whole device pixels (a fractional offset with nearest sampling lands on texel edges)
          float k0 = max(1.0, floor(lineW * dpr + 0.5));
          if (c0.a > 0.6) {
            float d0 = D(vUv);
            vec3 n0 = c0.rgb * 2.0 - 1.0;
            float farF = smoothstep(fade.x, fade.y, d0);
            float w = c0.a > 0.9 ? 1.0 : 0.5;
            vec2 px = texel * max(1.0, floor(lineW * dpr * mix(1.0, 0.75, farF) + 0.5));
            vec2 o[4];
            o[0] = vec2(px.x, 0.0); o[1] = vec2(0.0, px.y); o[2] = vec2(px.x, px.y) * 0.7071; o[3] = vec2(px.x, -px.y) * 0.7071;
            float t = thr.x + d0 * thr.y;
            for (int i = 0; i < 4; i++) {
              float a = D(vUv + o[i]), b = D(vUv - o[i]);
              float lap = a + b - 2.0 * d0;             // > 0: this pixel is on the near side of a depth break
              e = max(e, smoothstep(t, t * 2.5, lap));
              // creases: look both ways and ink only the nearer pixel of each pair (ties go to one side), so a
              // crease is as thin as a silhouette (fix 12-16, art review 3; before, both pixels were inked)
              vec4 na = texture2D(tNormal, vUv + o[i]);
              if (na.a > 0.6 && a >= d0) e = max(e, creaseAt(na, n0));
              vec4 nb = texture2D(tNormal, vUv - o[i]);
              if (nb.a > 0.6 && b > d0) e = max(e, creaseAt(nb, n0));
            }
            e *= w * mix(1.0, 0.55, farF);
            col = mix(col, mix(inkNear, inkFar, farF), e);
          }
          if (hasMask > 0.5) {
            vec4 m0 = texture2D(tMask, vUv);
            vec2 rOut = texel * max(1.0, floor(0.5 * k0 + 0.5)), rIn = texel * k0;
            vec2 mx = vec2(0.0), mn = vec2(1.0);
            for (int i = 0; i < 8; i++) {
              float ang = float(i) * 0.785398;
              vec2 dir = vec2(cos(ang), sin(ang));
              mx = max(mx, texture2D(tMask, vUv + dir * rOut).rg);
              mn = min(mn, texture2D(tMask, vUv + dir * rIn).rg);
            }
            float inS = step(0.5, m0.r), inH = step(0.5, m0.g);
            float edgeS = step(0.5, mx.x) * (1.0 - inS);   // a thin ring just outside the object
            float edgeH = step(0.5, mx.y) * (1.0 - inH);
            // the object's own silhouette ink takes the outline colour: one coloured line, not a dark one beside it
            float silS = inS * (1.0 - step(0.5, mn.x)) * step(0.3, e);
            float silH = inH * (1.0 - step(0.5, mn.y)) * step(0.3, e);
            col = mix(col, tintCol, 0.09 * inH * (1.0 - inS));
            col = mix(col, hovCol, max(edgeH, silH) * 0.95);
            col = mix(col, selCol, max(edgeS, silS));
          }
          gl_FragColor = vec4(toSRGB(col), 1.0);
        }`,
      depthTest: false, depthWrite: false,
    }));
    this.u = this.quad.material.uniforms;
  }

  setSize(w, h, dpr) {
    this.w = w; this.h = h;
    this.main.setSize(w, h); this.pre.setSize(w, h);
    this.mask.setSize(w, h);   // full resolution (fix 12-16): the half-size mask stepped the outline in 2-px blocks
    this.u.texel.value.set(1 / w, 1 / h);
    this.u.dpr.value = dpr;
  }

  setFade(defaultDist) {
    this.u.fade.value.set(defaultDist * this.params.fadeStart, defaultDist * this.params.fadeEnd);
  }

  /** highlight = { sel: [meshes], hov: [meshes] } */
  render(scene, camera, highlight) {
    const r = this.renderer, bg = scene.background, cam = camera;
    const savedMask = cam.layers.mask;
    r.setClearColor(0x000000, 0);
    // 1. prepass: normals + marker alpha + depth
    scene.background = null;
    r.setRenderTarget(this.pre);
    r.setClearColor(new THREE.Color().setRGB(.5, .5, 1, THREE.LinearSRGBColorSpace), 0);
    r.clear(true, true, false);
    const sm = r.shadowMap.enabled; r.shadowMap.enabled = false;
    cam.layers.set(L.INK); scene.overrideMaterial = this.matNear; r.render(scene, cam);
    r.autoClear = false;
    cam.layers.set(L.FAR); scene.overrideMaterial = this.matFar; r.render(scene, cam);
    cam.layers.set(L.CLOUD); scene.overrideMaterial = this.matCloud; r.render(scene, cam);
    // 2. highlight mask
    const hasMask = highlight && (highlight.sel.length || highlight.hov.length);
    if (hasMask) {
      r.setRenderTarget(this.mask); r.setClearColor(0x000000, 0); r.clear(true, false, false);
      cam.layers.set(L.MASK);
      for (const [list, mat] of [[highlight.sel, this.matSel], [highlight.hov, this.matHov]]) {
        if (!list.length) continue;
        for (const m of list) m.layers.enable(L.MASK);
        scene.overrideMaterial = mat; r.render(scene, cam);
        for (const m of list) m.layers.disable(L.MASK);
      }
    }
    r.autoClear = true;
    r.shadowMap.enabled = sm;
    scene.overrideMaterial = null;
    scene.background = bg;
    // 3. main colour pass
    cam.layers.mask = (1 << L.INK) | (1 << L.CLOUD) | (1 << L.OVERLAY) | (1 << L.FAR);
    r.setRenderTarget(this.main);
    r.setClearColor(0xffffff, 1);
    r.render(scene, cam);
    // 4. ink + outline + output
    this.u.near.value = cam.near; this.u.far.value = cam.far;
    this.u.hasMask.value = hasMask ? 1 : 0;
    r.setRenderTarget(null);
    this.quad.render(r);
    cam.layers.mask = savedMask;
  }

  dispose() {
    this.main.dispose(); this.pre.dispose(); this.mask.dispose();
    this.matNear.dispose(); this.matFar.dispose(); this.matCloud.dispose(); this.matSel.dispose(); this.matHov.dispose();
    this.quad.material.dispose(); this.quad.dispose();
  }
}
