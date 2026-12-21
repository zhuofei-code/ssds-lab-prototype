// Screen-space sky gradient. The same curve is used by the haze in the toon shader, so far
// scenery dissolves exactly into the background behind it.
import * as THREE from 'three';

export const SKY = { top: '#7FB8C9', bottom: '#E9F1EE' };
// fraction of screen height (0 = bottom) -> mix factor towards the top colour
export const SKY_CURVE = [0.10, 1.0];   // smoothstep edges
export const SKY_GLSL = /* glsl */`
vec3 skyAt(float y){ float t = clamp((y - ${SKY_CURVE[0].toFixed(3)}) / (${SKY_CURVE[1].toFixed(3)} - ${SKY_CURVE[0].toFixed(3)}), 0.0, 1.0); t = t*t*(3.0-2.0*t); return mix(uSkyBottom, uSkyTop, t); }
`;

export function skyUniforms() {
  return {
    uSkyTop: { value: new THREE.Color(SKY.top) },
    uSkyBottom: { value: new THREE.Color(SKY.bottom) },
  };
}

/** 4 x 512 canvas texture drawn row by row with the mix done in linear space */
export function makeSkyTexture() {
  const H = 512, cv = document.createElement('canvas'); cv.width = 4; cv.height = H;
  const g = cv.getContext('2d');
  const top = new THREE.Color(SKY.top), bot = new THREE.Color(SKY.bottom), c = new THREE.Color();
  for (let row = 0; row < H; row++) {
    const y = 1 - (row + .5) / H;            // canvas row 0 is the top of the screen
    let t = Math.min(1, Math.max(0, (y - SKY_CURVE[0]) / (SKY_CURVE[1] - SKY_CURVE[0])));
    t = t * t * (3 - 2 * t);
    c.copy(bot).lerp(top, t);                  // linear mix
    g.fillStyle = '#' + c.getHexString();      // getHexString returns sRGB
    g.fillRect(0, row, 4, 1);
  }
  const tex = new THREE.CanvasTexture(cv);
  tex.colorSpace = THREE.SRGBColorSpace;
  tex.minFilter = THREE.LinearFilter; tex.magFilter = THREE.LinearFilter; tex.generateMipmaps = false;
  return tex;
}
