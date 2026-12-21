#!/usr/bin/env node
// Decipher Tower 3D · build one offline HTML page.
//   node web/build.cjs [--stub] [--world <file>] [--glb <path>|none] [--out <file>]
// - bundles web/main.js with esbuild (iife, minified, safari16.4 / chrome110);
//   the import 'WORLD3D' -> web/world3d/index.js, or -> web/world-stub.js with --stub or when world3d/index.js is missing,
//   or -> any module given with --world
// - inlines style.css, JetBrains Mono 400/500 (woff2, base64), the GLB (gzip + base64) and three.js's LICENSE
// - GLB: --glb <path>; default build/floor1.glb (made by scene/build.py), else none.
//   Stub builds leave the GLB out unless --glb is given (the 2D world does not use it).
// - writes --out (default ../dist/decipher-tower-3d.html, the file the website links to).
// - needs `npm install` at the top of the repo (esbuild, three, @fontsource/jetbrains-mono).
// Python (Pyodide) still loads from the jsDelivr CDN at run time, as in the 2D version.
'use strict';
const fs = require('fs'), path = require('path'), zlib = require('zlib');
const esbuild = require('esbuild');

const WEB = __dirname, V3D = path.dirname(WEB);
const argv = process.argv.slice(2), arg = (k) => { const i = argv.indexOf(k); return i >= 0 ? argv[i + 1] : undefined; };
const W3D = path.join(WEB, 'world3d', 'index.js');
const custom = arg('--world') ? path.resolve(arg('--world')) : null;
const stub = !custom && (argv.includes('--stub') || !fs.existsSync(W3D));
const out = path.resolve(arg('--out') || path.join(V3D, '..', 'dist', 'decipher-tower-3d.html'));

// a package's folder in the nearest node_modules above this folder (npm install at the top of the repo puts them there)
function pkgDir(name) {
  for (let d = V3D; ; d = path.dirname(d)) {
    const p = path.join(d, 'node_modules', name);
    if (fs.existsSync(path.join(p, 'package.json'))) return p;
    if (path.dirname(d) === d) throw new Error('cannot find ' + name + ': run npm install at the top of the repo');
  }
}

function pickGlb() {
  const g = arg('--glb');
  if (g === 'none') return null;
  if (g) { const p = path.resolve(g); if (!fs.existsSync(p)) throw new Error('no GLB at ' + p); return p; }
  if (stub) return null;
  for (const c of ['../build/floor1.glb']) { const p = path.resolve(WEB, c); if (fs.existsSync(p)) return p; }
  return null;
}

(async () => {
  const t0 = Date.now();
  const world = custom || (stub ? path.join(WEB, 'world-stub.js') : W3D);
  const alias = { name: 'world3d-alias', setup(b) { b.onResolve({ filter: /^WORLD3D$/ }, () => ({ path: world })); } };
  const res = await esbuild.build({
    entryPoints: [path.join(WEB, 'main.js')], bundle: true, write: false, format: 'iife',
    target: ['safari16.4', 'chrome110'], minify: true, legalComments: 'eof', charset: 'utf8',
    plugins: [alias], logLevel: 'warning', absWorkingDir: V3D,
  });
  let js = res.outputFiles[0].text;
  const usesThree = !stub;
  const lic = usesThree ? '/*! three.js (https://threejs.org)\n' + fs.readFileSync(path.join(pkgDir('three'), 'LICENSE'), 'utf8').replace(/\*\//g, '* /') + '*/\n' : '';
  js = lic + '/*! JetBrains Mono (embedded below as woff2) · SIL Open Font License 1.1 · https://github.com/JetBrains/JetBrainsMono */\n' + js;
  js = js.replace(/<\/script/gi, '<\\/script');
  if (js.includes('<!--')) console.warn('warning: the bundle contains "<!--"; check that the page still parses');

  const font = (w) => 'data:font/woff2;base64,' + fs.readFileSync(path.join(pkgDir('@fontsource/jetbrains-mono'), 'files', `jetbrains-mono-latin-${w}-normal.woff2`)).toString('base64');
  const glbPath = pickGlb();
  let glb64 = '', glbInfo = 'none';
  if (glbPath) {
    const raw = fs.readFileSync(glbPath), gz = zlib.gzipSync(raw, { level: 9 });
    glb64 = gz.toString('base64');
    glbInfo = `${path.relative(V3D, glbPath)} (${(raw.length / 1024).toFixed(0)} KB raw, ${(gz.length / 1024).toFixed(0)} KB gzip)`;
  }
  const css = fs.readFileSync(path.join(WEB, 'style.css'), 'utf8');
  let html = fs.readFileSync(path.join(WEB, 'page.html'), 'utf8');
  const put = (k, v) => { if (html.split(k).length !== 2) throw new Error('placeholder ' + k + ' must appear once in page.html'); html = html.replace(k, () => v); };
  // order matters: the bundle goes in last, so placeholders inside it are never touched
  put('__GLB__', glb64);
  put('__FONT400__', font(400));
  put('__FONT500__', font(500));
  put('/*CSS*/', css);
  put('/*JS*/', js);
  fs.mkdirSync(path.dirname(out), { recursive: true });
  fs.writeFileSync(out, html);
  const kb = (n) => (n / 1024).toFixed(0) + ' KB';
  console.log(`built ${path.relative(process.cwd(), out) || out}  ${kb(Buffer.byteLength(html))}  world=${custom ? path.relative(V3D, custom) : stub ? 'stub' : 'world3d'}  js=${kb(Buffer.byteLength(js))}  glb=${glbInfo}  ${Date.now() - t0} ms`);
})().catch((e) => { console.error(e.message || e); process.exit(1); });
