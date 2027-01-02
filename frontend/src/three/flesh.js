import * as THREE from 'three'

/** Clock and body rhythms shared by every part of the body. */
export const life = { uTime: { value: 0 }, uBeat: { value: 0 }, uBreath: { value: 0 }, uLook: { value: new THREE.Vector3() } }
export const MODE = { still: 0, heart: 1, lungs: 2, gut: 3, vessel: 4, muscle: 5, stomach: 6, brain: 7, bone: 8 }

const vertexShader = /* glsl */ `
attribute vec4 color;
#ifdef MUSCLE
attribute vec4 _aux;
varying vec3 vAux;
#endif
#ifdef PICTURE
varying vec2 vUv;
#endif
uniform float uTime, uBeat, uBreath, uAct, uSwell;
uniform int uKind;
uniform vec3 uCenter, uLook;
invariant gl_Position;
varying vec3 vN, vV, vC, vP;
varying float vA;
void main() {
  vec4 w = modelMatrix * vec4(position, 1.0); vP = w.xyz;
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
  // he turns his head towards the viewer's hand, and shifts his weight a little
  { float k = smoothstep(1.375, 1.5, w.y), a1 = uLook.x * k, a2 = uLook.y * k; vec3 pv = vec3(0.0, 1.45, -0.012), q = w.xyz - pv;
    mat2 yaw = mat2(cos(a1), -sin(a1), sin(a1), cos(a1)), nod = mat2(cos(a2), -sin(a2), sin(a2), cos(a2));
    q.yz = nod * q.yz; n.yz = nod * n.yz; q.xz = yaw * q.xz; n.xz = yaw * n.xz; w.xyz = pv + q; w.x += uLook.z * w.y * w.y; }
  #ifdef MUSCLE
    vAux = _aux.xyz;
  #endif
  #ifdef PICTURE
    vUv = uv;
  #endif
  vA = a; vC = color.rgb * color.rgb; vN = n; vV = cameraPosition - w.xyz;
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
#ifdef PICTURE
uniform sampler2D uMap;
varying vec2 vUv;
#endif
uniform sampler2D uDetail;
uniform vec3 uRough, uVein;
uniform float uFine;
// the small unevenness, the mottling and the fine vessels of moist tissue, laid over each part from three sides
vec4 side(vec2 uv, out vec2 g) { vec4 t = texture2D(uDetail, uv); g = t.rg * 2.0 - 1.0; return t; }
void main() {
  // the part appears from below
  float h = (vP.y - uSpan.x) / uSpan.y + 0.035 * sin(vP.x * 90.0 + vP.y * 40.0) * sin(vP.z * 80.0);
  float edge = uShow * 1.14 - 0.07 - h;
  if (edge < 0.0) discard;
  if (vP.x * uHalf > 0.0) discard;
  #ifdef DEPTH
    gl_FragColor = vec4(0.0); return;
  #else
  vec3 V = normalize(vV), N = normalize(vN);
  if (!gl_FrontFacing) N = -N;
  vec3 c = vC; float cover = 1.0, grain = 0.0;
  #ifdef PICTURE
    vec4 t = texture2D(uMap, vUv); cover = t.a; c = t.rgb * t.rgb;
    #ifdef SKIN
      vec3 dx = dFdx(vP), dy = dFdy(vP), r1 = cross(dy, N), r2 = cross(N, dx); float det = dot(dx, r1), lum = dot(c, vec3(0.5));
      N = normalize(abs(det) * N - sign(det) * (dFdx(lum) * r1 + dFdy(lum) * r2) * 0.0045);
    #endif
  #else
    vec3 A = abs(N), q = vP * uFine; vec2 g;
    #ifdef FINE
      A = pow(A, vec3(5.0)); A /= A.x + A.y + A.z; vec2 g2, g3;
      vec4 t = side(q.zy, g) * A.x + side(q.xz, g2) * A.y + side(q.xy, g3) * A.z;
      vec3 dent = vec3(0.0, g.y, g.x) * A.x + vec3(g2.x, 0.0, g2.y) * A.y + vec3(g3.x, g3.y, 0.0) * A.z;
    #else
      float sx = step(max(A.y, A.z), A.x), sy = (1.0 - sx) * step(A.z, A.y), sz = 1.0 - sx - sy;
      vec4 t = side(sx * q.zy + sy * q.xz + sz * q.xy, g); vec3 dent = sx * vec3(0.0, g.y, g.x) + sy * vec3(g.x, 0.0, g.y) + sz * vec3(g.x, g.y, 0.0);
    #endif
    N = normalize(N - uRough.x * (dent - N * dot(dent, N))); grain = t.b - 0.5;
    c *= 1.0 + 2.0 * uRough.y * grain; c = mix(c, uVein * (0.6 + dot(vC, vec3(0.5))), t.a * uRough.z);
  #endif
  vec3 R = normalize(vec3(V.z, 0.0, -V.x));
  float f = 1.0 - max(dot(N, V), 0.0);
  #ifdef MUSCLE
    // fine fibres that run along each muscle
    float fib = sin(vAux.x * 330.0 + sin(vA * 9.0 + vAux.y * 40.0) * 2.0) * 0.5 + sin(vAux.x * 790.0) * 0.3;
    c *= 1.0 + 0.2 * fib * vAux.z;
  #endif
  c = mix(c, vec3(dot(c, vec3(0.3, 0.5, 0.2))) * vec3(0.86, 0.9, 0.95), uFade * (0.62 + 0.2 * sin(uTime * 1.7)));
  c = mix(c, uColor * (0.35 + 0.75 * dot(vC, vec3(0.34))) * 1.1, uTint * (0.72 + 0.2 * sin(uTime * 2.2)));
  // a large window in the upper left of the room, a bright wall on the other side, light that scatters inside the tissue
  float key = dot(N, normalize(V * 0.85 - R * 0.6 + vec3(0.0, 0.8, 0.0)));
  vec3 wrap = max((vec3(key) + vec3(0.42, 0.28, 0.22)) / vec3(1.42, 1.28, 1.22), 0.0);
  float back = max(dot(N, normalize(R * 0.9 - V * 0.35 + vec3(0.0, 0.2, 0.0))), 0.0);
  vec3 lit = c * (wrap * vec3(1.32, 1.26, 1.2) + (0.5 + 0.5 * N.y) * vec3(0.25, 0.29, 0.32) + back * vec3(0.27, 0.32, 0.36) + vec3(0.155, 0.165, 0.175));
  float s = max(dot(N, normalize(V * 1.8 - R * 0.6 + vec3(0.0, 0.8, 0.0))), 0.0); s *= s; s *= s; s *= s; float s2 = s * s; s2 *= s2;
  #ifdef SKIN
    lit += s * (0.06 + 0.05 * grain) + s2 * 0.05 + f * f * f * 0.06;
  #else
    lit += (s * 0.07 + s2 * (0.3 + 0.4 * grain) + f * f * f * 0.1) * uGloss;
  #endif
  // the effect of the nutrient: its colour travels through the part
  float wave = 0.5 + 0.5 * sin(vA * uWaves - uTime * 2.4); wave *= wave; wave *= wave;
  if (uKind == 7) {
    wave = 0.5 + 0.5 * sin(vP.x * 95.0 + uTime * 2.1) * sin(vP.y * 80.0 - uTime * 1.6) * sin(vP.z * 85.0 + uTime * 1.3 + 1.0); wave *= wave; wave *= wave; wave *= wave * 1.6;
  }
  #ifdef MUSCLE
    wave *= 0.5;
  #endif
  lit = mix(lit, uColor * (0.55 + 0.6 * max(key, 0.0)) + s2 * 0.3 * uGloss, min(1.0, uGlow * (wave * 0.62 + f * f * 0.34)));
  // outer layers turn into a thin milky film when something deeper is explained
  float ff = f * f; vec3 film = uGlassColor * (1.0 - 0.38 * ff) + s2 * 0.25;
  float fa = (0.055 + 0.62 * ff * f + 0.05 * back) * uGlassMax;
  vec3 o = mix(lit, mix(film, uColor, uGlow * wave * 0.5), uGlass);
  float alpha = mix(1.0, fa, uGlass);
  float rim = 1.0 - smoothstep(0.0, 0.05, edge);
  if (uShow < 0.995) { o = mix(o, vec3(1.0, 0.95, 0.88), rim * 0.75); alpha = max(alpha, rim * 0.55); }
  #ifdef FACE
    alpha *= cover * (1.0 - uGlass); if (alpha < 0.02) discard;
  #endif
  o = o / (1.0 + max(max(o.r, o.g), o.b) * 0.24) * 1.16;
  gl_FragColor = vec4(sqrt(max(o, 0.0)), alpha);
  #endif
}`

/** A small picture that repeats in all directions: slope of the surface (red, green), mottling (blue), fine vessels (alpha). Worked out once at the start. */
let detail
function tissue() {
  if (detail) return detail
  const n = 256, h = new Float32Array(n * n), px = new Uint8Array(n * n * 4), rnd = (x, y, k) => { const s = Math.sin(x * 127.1 + y * 311.7 + k * 74.7) * 43758.5453; return s - Math.floor(s) }
  const grid = (c, k) => Float32Array.from({ length: c * c }, (_, i) => rnd(i % c, Math.floor(i / c), k)), ease = (t) => t * t * (3 - 2 * t)
  const noise = (c, k) => { const g = grid(c, k); return (x, y) => { x = ((x * c) % c + c) % c; y = ((y * c) % c + c) % c; const a = Math.floor(x), b = Math.floor(y), u = ease(x - a), v = ease(y - b), a1 = (a + 1) % c, b1 = (b + 1) % c; return (g[b * c + a] * (1 - u) + g[b * c + a1] * u) * (1 - v) + (g[b1 * c + a] * (1 - u) + g[b1 * c + a1] * u) * v } }
  const rough = [[16, 1], [34, 0.7], [70, 0.42], [128, 0.2]].map(([c, w], k) => [noise(c, k), w]), spots = [[5, 1], [11, 0.7], [26, 0.45], [60, 0.3]].map(([c, w], k) => [noise(c, k + 9), w]), bend = [noise(7, 21), noise(7, 22)], lines = [noise(5, 31), noise(9, 32), noise(17, 33)]
  const sum = (l, x, y) => l.reduce((t, [f, w]) => t + f(x, y) * w, 0) / l.reduce((t, [, w]) => t + w, 0)
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) {
    const u = x / n, v = y / n, i = y * n + x, bx = u + (bend[0](u, v) - 0.5) * 0.1, by = v + (bend[1](u, v) - 0.5) * 0.1; h[i] = sum(rough, u, v)
    const line = Math.max(...lines.map((f, k) => Math.exp(-(((f(bx, by) - 0.5) / [0.018, 0.022, 0.03][k]) ** 2)) * [1, 0.75, 0.5][k]))
    px[i * 4 + 2] = 255 * Math.min(1, Math.max(0, 0.5 + (sum(spots, u, v) - 0.5) * 1.7)); px[i * 4 + 3] = 255 * line
  }
  for (let y = 0; y < n; y++) for (let x = 0; x < n; x++) { const i = y * n + x, at = (a, b) => h[((y + b + n) % n) * n + ((x + a + n) % n)], s = (d) => Math.min(255, Math.max(0, 127.5 + d * 900)); px[i * 4] = s(at(1, 0) - at(-1, 0)); px[i * 4 + 1] = s(at(0, 1) - at(0, -1)) }
  detail = new THREE.DataTexture(px, n, n); detail.wrapS = detail.wrapT = THREE.RepeatWrapping; detail.magFilter = THREE.LinearFilter; detail.minFilter = THREE.LinearMipmapLinearFilter; detail.generateMipmaps = true; detail.needsUpdate = true
  return detail
}

/** One kind of tissue. map: a picture of the surface (skin, eyes, brows). rough: strength of unevenness, mottling and fine vessels. fine: detail from three sides at once, for computers with a graphics chip. */
export function flesh({ kind = 'still', center = [0, 1, 0], span = [0, 1.66], glass = '#b9a79a', glassMax = 1, gloss = 1, waves = 14, map = null, skin = false, face = false, fine = false, rough = [0.16, 0.12, 0.1], scale = 20, vein = '#8f2f2a' }) {
  const defines = {}
  if (kind === 'muscle') defines.MUSCLE = ''
  if (map) { map.colorSpace = THREE.NoColorSpace; map.anisotropy = 8; map.needsUpdate = true; defines.PICTURE = '' }
  if (skin) defines.SKIN = ''
  if (face) defines.FACE = ''
  if (fine) defines.FINE = ''
  return new THREE.ShaderMaterial({
    vertexShader, fragmentShader, defines, transparent: true, side: THREE.FrontSide,
    uniforms: {
      ...life, uKind: { value: MODE[kind] }, uWaves: { value: waves }, uShow: { value: 0 }, uGlass: { value: 0 }, uAct: { value: 0 }, uGlow: { value: 0 }, uTint: { value: 0 }, uFade: { value: 0 }, uHalf: { value: 0 }, uSwell: { value: 0 }, uMap: { value: map },
      uDetail: { value: tissue() }, uRough: { value: new THREE.Vector3(...rough) }, uFine: { value: scale }, uVein: { value: new THREE.Color(vein) },
      uGloss: { value: gloss }, uGlassMax: { value: glassMax }, uColor: { value: new THREE.Color('#8ef0c6') }, uGlassColor: { value: new THREE.Color(glass) }, uCenter: { value: new THREE.Vector3(...center) }, uSpan: { value: new THREE.Vector2(...span) },
    },
  })
}
/** The same surface without colour: drawn first, so that only the outermost film of a transparent skin is seen. */
export function cover(mat) {
  const m = new THREE.ShaderMaterial({ vertexShader, fragmentShader, defines: { ...mat.defines, DEPTH: '' }, transparent: true, colorWrite: false, depthWrite: true }); m.uniforms = mat.uniforms
  return m
}
