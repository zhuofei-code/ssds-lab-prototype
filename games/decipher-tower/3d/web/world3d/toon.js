// Toon look: three flat bands per STYLE-3D.md, plus world-space haze that fades towards the
// screen-space sky colour behind each pixel.
//   lit    = base
//   mid    = base * (.85,.85,.93)
//   shadow = base * (.55,.55,.77)   (lavender, never grey)
// The bands come from one gradient map (shadow / mid / lit) and two lights:
//   ambient = shadow multiplier, sun = 1 - shadow, gradient mid value = (mid - shadow) / sun.
import * as THREE from 'three';
import { SKY_GLSL, skyUniforms } from './sky.js';

// Two presets. 'palette' (default) makes the stone come out exactly as STYLE-3D's stone triplet
// #F4F2EE / #DCD7E4 / #B3AACB (multipliers measured in linear light); 'brief' is the older
// (.85,.85,.93) / (.55,.55,.77) pair from the Lakeside viewer, which gives a weaker top/left split.
export const BAND_PRESETS = {
  palette: { shadow: [0.498, 0.453, 0.698], mid: [0.791, 0.765, 0.907] },
  brief: { shadow: [0.55, 0.55, 0.77], mid: [0.85, 0.85, 0.93] },
};
export const BANDS = {
  ...BAND_PRESETS.palette,
  // fix 12-16 (art review 4): 0.06 -> 0.12. The chamfer walls (normal -X-Y) sit at N.L ~0.07; just above the old cut
  // the PCF filter dithered acne and penumbrae across them. Now they are evenly in the shadow band.
  cut1: 0.12,   // dot(N, sun) below this -> shadow band
  cut2: 0.40,   // below this -> mid band, above -> lit
};

let _gradient = null;
/** RGB gradient: shadow / mid / lit. The mid value is per channel so mid = base * BANDS.mid exactly. */
export function gradientMap() {
  if (_gradient) return _gradient;
  const n = 256, data = new Uint8Array(n * 4);
  const g = [0, 1, 2].map(i => Math.round(255 * (BANDS.mid[i] - BANDS.shadow[i]) / (1 - BANDS.shadow[i])));
  for (let i = 0; i < n; i++) {
    const dot = (i + .5) / n * 2 - 1;
    for (let c = 0; c < 3; c++) data[i * 4 + c] = dot < BANDS.cut1 ? 0 : dot < BANDS.cut2 ? g[c] : 255;
    data[i * 4 + 3] = 255;
  }
  const t = new THREE.DataTexture(data, n, 1, THREE.RGBAFormat);
  t.minFilter = t.magFilter = THREE.NearestFilter; t.generateMipmaps = false; t.needsUpdate = true;
  _gradient = t;
  return t;
}

/** Lights that turn the gradient into the three bands. Intensity PI cancels the Lambert 1/PI. */
export function makeBandLights() {
  const sh = BANDS.shadow;
  const amb = new THREE.AmbientLight(0xffffff, Math.PI);
  amb.color.setRGB(sh[0], sh[1], sh[2], THREE.LinearSRGBColorSpace);
  const sun = new THREE.DirectionalLight(0xffffff, Math.PI);
  sun.color.setRGB(1 - sh[0], 1 - sh[1], 1 - sh[2], THREE.LinearSRGBColorSpace);
  return { amb, sun };
}

// ---------------------------------------------------------------- haze
// Shared uniforms: updating .value here updates every hazed material at once.
export const HAZE = {
  uHazeCenter: { value: new THREE.Vector3() },
  uHazeR: { value: new THREE.Vector3(48, 175, 0.78) },    // radial start, end, max
  uHazeH: { value: new THREE.Vector3(20, 80, 0.55) },     // height above floor start, end, max
  uHazeD: { value: new THREE.Vector3(-5, -38, 0.75) },    // depth below floor start, end, max
  uViewH: { value: 900 },
  ...skyUniforms(),
};

const HAZE_PARS = /* glsl */`
uniform vec3 uHazeCenter; uniform vec3 uHazeR; uniform vec3 uHazeH; uniform vec3 uHazeD;
uniform float uViewH; uniform vec3 uSkyTop; uniform vec3 uSkyBottom; uniform float uHazeExtra;
varying vec3 vHazeW;
${SKY_GLSL}
float hazeAmount(vec3 w){
  float r = length(w.xz - uHazeCenter.xz);
  float h = w.y - uHazeCenter.y;
  float hz = smoothstep(uHazeR.x, uHazeR.y, r) * uHazeR.z;
  hz = max(hz, smoothstep(uHazeH.x, uHazeH.y, h) * uHazeH.z);
  hz = max(hz, smoothstep(uHazeD.x, uHazeD.y, h) * uHazeD.z);
  return clamp(hz + uHazeExtra, 0.0, 0.94);
}
`;
const HAZE_APPLY = /* glsl */`
  gl_FragColor.rgb = mix(gl_FragColor.rgb, skyAt(gl_FragCoord.y / uViewH), hazeAmount(vHazeW));
`;

const GRADIENT_RGB = /* glsl */`
#ifdef USE_GRADIENTMAP
  uniform sampler2D gradientMap;
#endif
vec3 getGradientIrradiance( vec3 normal, vec3 lightDirection ) {
  float dotNL = dot( normal, lightDirection );
  vec2 coord = vec2( dotNL * 0.5 + 0.5, 0.0 );
  #ifdef USE_GRADIENTMAP
    return texture2D( gradientMap, coord ).rgb;
  #else
    vec2 fw = fwidth( coord ) * 0.5;
    return mix( vec3( 0.7 ), vec3( 1.0 ), smoothstep( 0.7 - fw.x, 0.7 + fw.x, coord.x ) );
  #endif
}
`;

// Focus cutaway: while an object is focused, scenery inside the view cone from the camera to (just in front of)
// its face is discarded, so props between the camera and the face never hide the text. Elliptical cone matched to
// the face (uCutRW x uCutRH at the far end), never below uCutFloor, never inside the character's keep-out cylinder.
export const CUT = {
  uCutA: { value: new THREE.Vector3() }, uCutB: { value: new THREE.Vector3() }, uCutRight: { value: new THREE.Vector3(1, 0, 0) },
  uCutRW: { value: 1 }, uCutRH: { value: 1 }, uCutK: { value: 0 }, uCutFloor: { value: -1e9 },
  uKeep: { value: new THREE.Vector4(0, -1e9, 0, 0.55) },
};
export const CUT_PARS = /* glsl */`
uniform vec3 uCutA; uniform vec3 uCutB; uniform vec3 uCutRight; uniform float uCutRW; uniform float uCutRH;
uniform float uCutK; uniform float uCutFloor; uniform vec4 uKeep;
bool cutAway(vec3 w){
  if (uCutK < 0.001 || w.y < uCutFloor) return false;
  vec3 ab = uCutB - uCutA; float L = length(ab); vec3 d = ab / L;
  float t = dot(w - uCutA, d);
  if (t <= 0.0 || t >= L) return false;
  vec3 q = w - (uCutA + d * t);
  vec3 up = normalize(cross(uCutRight, d));
  float s = (t / L) * uCutK;
  float x = dot(q, uCutRight) / max(uCutRW * s, 1e-3);
  float y = dot(q, up) / max(uCutRH * s, 1e-3);
  if (x * x + y * y > 1.0) return false;
  vec2 kd = w.xz - uKeep.xz;
  if (dot(kd, kd) < uKeep.w * uKeep.w && w.y < uKeep.y + 1.9) return false;
  return true;
}
`;

/** Patch a built-in material (toon / basic) with the haze. extra = additional haze (Far scenery); cut = focus cutaway. */
export function addHaze(mat, extra = 0, cut = false) {
  mat.userData.hazeExtra = { value: extra };
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, HAZE, { uHazeExtra: mat.userData.hazeExtra }, cut ? CUT : {});
    shader.vertexShader = shader.vertexShader
      .replace('void main() {', 'varying vec3 vHazeW;\nvoid main() {')
      .replace('#include <project_vertex>', '#include <project_vertex>\n\tvHazeW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('#include <gradientmap_pars_fragment>', GRADIENT_RGB)
      .replace('void main() {', HAZE_PARS + (cut ? CUT_PARS + '\nvoid main() {\n\tif (cutAway(vHazeW)) discard;' : '\nvoid main() {'))
      .replace('#include <tonemapping_fragment>', HAZE_APPLY + '\n\t#include <tonemapping_fragment>');
  };
  mat.customProgramCacheKey = () => cut ? 'haze1cut' : 'haze1';
  return mat;
}

/** Same cutaway for a prepass material (normal/depth), so the ink matches the cut colour pass.
 *  hazeInk (0..1): where the haze (without the Far extra) passes this, write prepass alpha 0.5 (like clouds: the surface
 *  still hides ink behind it but gets none of its own), so scenery hazed into the sky leaves no ghost outline. */
export function addCut(mat, { hazeInk = 0 } = {}) {
  mat.onBeforeCompile = (shader) => {
    Object.assign(shader.uniforms, CUT, hazeInk ? { uHazeCenter: HAZE.uHazeCenter, uHazeR: HAZE.uHazeR, uHazeH: HAZE.uHazeH, uHazeD: HAZE.uHazeD } : {});
    shader.vertexShader = shader.vertexShader
      .replace('void main() {', 'varying vec3 vCutW;\nvoid main() {')
      .replace('#include <project_vertex>', '#include <project_vertex>\n\tvCutW = (modelMatrix * vec4(transformed, 1.0)).xyz;');
    shader.fragmentShader = shader.fragmentShader
      .replace('void main() {', 'varying vec3 vCutW;\n' + CUT_PARS + (hazeInk ? INK_HAZE_PARS : '') + '\nvoid main() {\n\tif (cutAway(vCutW)) discard;');
    if (hazeInk) {
      const tail = 'gl_FragColor = vec4( normalize( normal ) * 0.5 + 0.5, diffuseColor.a );';
      if (!shader.fragmentShader.includes(tail)) console.warn('[world3d] haze ink: normal shader changed; far ink is not faded');
      shader.fragmentShader = shader.fragmentShader.replace(tail, tail + `\n\tif (inkHaze(vCutW) > ${hazeInk.toFixed(3)}) gl_FragColor.a = 0.5;`);
    }
  };
  mat.customProgramCacheKey = () => (hazeInk ? 'cut1haze' : 'cut1');
  return mat;
}
const INK_HAZE_PARS = /* glsl */`
uniform vec3 uHazeCenter; uniform vec3 uHazeR; uniform vec3 uHazeH; uniform vec3 uHazeD;
float inkHaze(vec3 w){
  float r = length(w.xz - uHazeCenter.xz);
  float h = w.y - uHazeCenter.y;
  float hz = smoothstep(uHazeR.x, uHazeR.y, r) * uHazeR.z;
  hz = max(hz, smoothstep(uHazeH.x, uHazeH.y, h) * uHazeH.z);
  hz = max(hz, smoothstep(uHazeD.x, uHazeD.y, h) * uHazeD.z);
  return hz;
}
`;

/** Toon material with the band gradient and haze. */
export function makeToon(color, { map = null, vertexColors = false, side = THREE.DoubleSide, extra = 0, emissive = 0x000000, cut = false } = {}) {
  const m = new THREE.MeshToonMaterial({ color, gradientMap: gradientMap(), map, vertexColors, side, emissive });
  return addHaze(m, extra, cut);
}

/** Clouds: soft two-tone white/lavender, no ink, hazed with distance. */
export function makeCloudMaterial(sunDir) {
  return new THREE.ShaderMaterial({
    uniforms: {
      ...HAZE, uHazeExtra: { value: 0.0 },
      uSun: { value: sunDir.clone() },
      uLit: { value: new THREE.Color('#FFFFFF') },
      uShade: { value: new THREE.Color('#D9D5E8') },
    },
    vertexShader: /* glsl */`
      varying vec3 vN; varying vec3 vHazeW;
      void main(){
        vN = normalize(mat3(modelMatrix) * normal);
        vec4 w = modelMatrix * vec4(position, 1.0); vHazeW = w.xyz;
        gl_Position = projectionMatrix * viewMatrix * w;
      }`,
    fragmentShader: /* glsl */`
      uniform vec3 uSun, uLit, uShade;
      varying vec3 vN;
      ${HAZE_PARS.replace('varying vec3 vHazeW;', 'varying vec3 vHazeW;')}
      void main(){
        float d = dot(normalize(vN), uSun);
        vec3 c = mix(uShade, uLit, smoothstep(-0.05, 0.30, d));
        gl_FragColor = vec4(c, 1.0);
        ${HAZE_APPLY}
      }`,
  });
}
