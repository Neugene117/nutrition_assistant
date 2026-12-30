import * as THREE from 'three'

/** Clock and body rhythms shared by every part of the body. */
export const life = { uTime: { value: 0 }, uBeat: { value: 0 }, uBreath: { value: 0 } }
export const MODE = { still: 0, heart: 1, lungs: 2, gut: 3, vessel: 4, muscle: 5, stomach: 6, brain: 7, bone: 8 }

const vertexShader = /* glsl */ `
attribute vec4 color;
#ifdef MUSCLE
attribute vec4 _aux;
varying vec3 vAux;
#endif
uniform float uTime, uBeat, uBreath, uAct, uSwell;
uniform int uKind;
uniform vec3 uCenter;
varying vec3 vN, vV, vC, vP;
varying float vA;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0);
  vec3 n = normalize(mat3(modelMatrix) * normal);
  float a = color.a;
  #ifdef MUSCLE
    float f = uAct * (0.5 + 0.5 * sin(uTime * 2.3 + w.y * 3.2));
    w.xyz += n * f * _aux.z * 0.0052;
  #else
    if (uKind == 1) { // the upper chambers of the heart contract first, the lower ones follow
      float k = mix(uBeat, uSwell, step(0.62, a));
      w.xyz += (uCenter - w.xyz) * k * 0.085 - n * k * 0.0012;
    } else if (uKind == 2) { // breathing
      w.xyz += (w.xyz - uCenter) * vec3(0.055, 0.035, 0.075) * uBreath * (1.15 - 0.6 * a);
    } else if (uKind == 3) { // the gut squeezes the food forward
      float s = 0.5 + 0.5 * sin(a * 95.0 - uTime * 2.6); s *= s; s *= s;
      w.xyz += n * (0.0004 - 0.0021 * s) * (0.45 + 0.8 * uAct);
    } else if (uKind == 4) { // the pulse runs along the vessels
      float s = 0.5 + 0.5 * sin(a * 34.0 - uTime * 7.0); s *= s; s *= s;
      w.xyz += n * s * 0.0009;
    } else if (uKind == 6) { // the stomach churns, and swells when there is too much
      w.xyz += n * sin(a * 9.0 - uTime * 2.2) * 0.0022 * (0.5 + uAct) + n * uSwell * 0.006;
    }
  #endif
  #ifdef MUSCLE
    vAux = _aux.xyz;
  #endif
  vA = a; vC = color.rgb * color.rgb; vN = n; vP = w.xyz; vV = cameraPosition - w.xyz;
  gl_Position = projectionMatrix * viewMatrix * w;
}`

const fragmentShader = /* glsl */ `
uniform float uTime, uShow, uGlass, uAct, uGlow, uTint, uFade, uHalf, uGloss, uGlassMax, uWaves;
uniform int uKind;
uniform vec3 uColor, uGlassColor;
uniform vec2 uSpan;
varying vec3 vN, vV, vC, vP;
varying float vA;
#ifdef MUSCLE
varying vec3 vAux;
#endif
void main() {
  // the part grows from below, with a bright edge where new tissue appears
  float h = (vP.y - uSpan.x) / uSpan.y + 0.035 * sin(vP.x * 90.0 + vP.y * 40.0) * sin(vP.z * 80.0);
  float edge = uShow * 1.14 - 0.07 - h;
  if (edge < 0.0) discard;
  if (vP.x * uHalf > 0.0) discard;
  vec3 V = normalize(vV), N = normalize(vN);
  if (!gl_FrontFacing) N = -N;
  vec3 R = normalize(vec3(V.z, 0.0, -V.x));
  float f = 1.0 - max(dot(N, V), 0.0);
  vec3 c = vC;
  #ifdef MUSCLE
    // fine fibres that run along each muscle
    float fib = sin(vAux.x * 330.0 + sin(vA * 9.0 + vAux.y * 40.0) * 2.0) * 0.5 + sin(vAux.x * 790.0) * 0.3;
    c *= 1.0 + 0.2 * fib * vAux.z;
  #endif
  c = mix(c, vec3(dot(c, vec3(0.3, 0.5, 0.2))) * vec3(0.62, 0.72, 0.85), uFade * (0.62 + 0.2 * sin(uTime * 1.7)));
  c = mix(c, uColor * (0.35 + 0.75 * dot(vC, vec3(0.34))) * 1.25, uTint * (0.75 + 0.25 * sin(uTime * 2.2)));
  // key light from the upper left of the camera, a cool light behind, and light that scatters inside the tissue
  float key = dot(N, normalize(V * 0.8 - R * 0.55 + vec3(0.0, 0.75, 0.0)));
  float wrap = max((key + 0.35) / 1.35, 0.0);
  float back = max(dot(N, normalize(R * 0.8 - V * 0.6 + vec3(0.0, 0.35, 0.0))), 0.0);
  vec3 lit = c * (wrap * vec3(1.4, 1.3, 1.2) + (0.5 + 0.5 * N.y) * vec3(0.26, 0.31, 0.38) + 0.13);
  lit += c * vec3(1.0, 0.32, 0.22) * (1.0 - abs(key)) * 0.16;
  lit += back * back * vec3(0.32, 0.5, 0.62) * (0.35 + f);
  float s = max(dot(N, normalize(V * 1.8 - R * 0.55 + vec3(0.0, 0.75, 0.0))), 0.0); s *= s; s *= s; s *= s; float s2 = s * s; s2 *= s2;
  lit += (s * 0.1 + s2 * 0.42) * uGloss;
  // the effect of the nutrient: light that travels through the part
  float wave = 0.5 + 0.5 * sin(vA * uWaves - uTime * 2.4); wave *= wave; wave *= wave;
  if (uKind == 7) {
    wave = 0.5 + 0.5 * sin(vP.x * 95.0 + uTime * 2.1) * sin(vP.y * 80.0 - uTime * 1.6) * sin(vP.z * 85.0 + uTime * 1.3 + 1.0); wave *= wave; wave *= wave; wave *= wave * 1.6;
  }
  #ifdef MUSCLE
    wave *= 0.5;
  #endif
  lit += uColor * uGlow * (wave * 0.55 + f * f * 0.5 + 0.05);
  float g = f * f; vec3 glass = uGlassColor * (0.25 + 1.15 * g);
  float ga = (0.05 + 0.75 * g * f + 0.1 * back) * uGlassMax;
  vec3 o = mix(lit, glass + uColor * uGlow * wave * 0.3, uGlass);
  float alpha = mix(1.0, ga, uGlass);
  float rim = 1.0 - smoothstep(0.0, 0.07, edge);
  if (uShow < 0.995) { o += vec3(0.45, 0.95, 1.0) * rim * 1.4; alpha = max(alpha, rim * 0.8); }
  o = o / (1.0 + max(max(o.r, o.g), o.b) * 0.28) * 1.2;
  gl_FragColor = vec4(sqrt(max(o, 0.0)), alpha);
}`

export function flesh({ kind = 'still', center = [0, 1, 0], span = [0, 1.66], glass = '#7fd4ee', glassMax = 1, gloss = 1, waves = 14 }) {
  const c = new THREE.Color(glass)
  return new THREE.ShaderMaterial({
    vertexShader, fragmentShader, transparent: true, side: THREE.FrontSide,
    defines: kind === 'muscle' ? { MUSCLE: '' } : {},
    uniforms: {
      ...life, uKind: { value: MODE[kind] }, uWaves: { value: waves }, uShow: { value: 0 }, uGlass: { value: 0 }, uAct: { value: 0 }, uGlow: { value: 0 }, uTint: { value: 0 }, uFade: { value: 0 }, uHalf: { value: 0 }, uSwell: { value: 0 },
      uGloss: { value: gloss }, uGlassMax: { value: glassMax }, uColor: { value: new THREE.Color('#8ef0c6') }, uGlassColor: { value: c }, uCenter: { value: new THREE.Vector3(...center) }, uSpan: { value: new THREE.Vector2(...span) },
    },
  })
}
