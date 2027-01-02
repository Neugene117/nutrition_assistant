import { Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { CameraControls, useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import Table from './Table'
import { calm, graphics, keepMoving } from './Stage'
import { cover, flesh, life } from './flesh'
import { V } from '../version'

const url = (f) => `/models/anatomy/${graphics() === 'gpu' || FINE.includes(f) ? '' : 'lite/'}${f}.glb${V}`
const FINE = ['skin', 'heart', 'liver', 'stomach'] // small enough to be drawn in full detail everywhere
/* Every piece of anatomy: its file, the body parts it belongs to, how deep it lies (outer layers turn into a thin film when something deeper is explained) and how it moves. */
const PIECE = {
  skin: { file: 'skin', of: ['skin'], deep: 9, skin: true, glass: '#b88b70', waves: 26 },
  eyeballs: { file: 'skin', of: ['skin'], deep: 9.2, face: true, gloss: 1.6, cloth: true }, hair: { file: 'skin', of: ['skin'], deep: 9.3, face: true, gloss: 0, cloth: true },
  shorts: { file: 'skin', of: ['skin'], deep: 9.1, gloss: 0.05, rough: [0.05, 0.04, 0], scale: 60, glass: '#8d979e', glassMax: 0.8, waves: 26, cloth: true },
  muscles: { file: 'muscles', of: ['muscles'], deep: 8, kind: 'muscle', gloss: 0.6, rough: [0.1, 0.16, 0], scale: 26, glass: '#d68d7e', glassMax: 0.5, waves: 7 },
  musclesleft: { file: 'muscles', of: ['muscles'], left: true, deep: 8, kind: 'muscle', gloss: 0.6, rough: [0.1, 0.16, 0], scale: 26, glass: '#d68d7e', glassMax: 0.5, waves: 7 },
  bones: { file: 'bones', of: ['bones'], with: ['teeth', 'mouth'], deep: 7, kind: 'bone', gloss: 0.22, rough: [0.16, 0.16, 0], scale: 26, glass: '#c2b69f', glassMax: 0.5, waves: 60 },
  teeth: { file: 'bones', of: ['teeth', 'mouth', 'bones'], deep: 5, gloss: 1.3, rough: [0.03, 0.03, 0], waves: 9 },
  lungs: { file: 'lungs', of: ['lungs'], deep: 4, kind: 'lungs', center: [0, 1.25, 0], gloss: 0.75, rough: [0.2, 0.2, 0.42], scale: 13, vein: '#8a5a58', glass: '#d79d95', glassMax: 0.65 },
  airways: { file: 'lungs', of: ['lungs'], deep: 3, kind: 'lungs', center: [0, 1.25, 0], rough: [0.12, 0.12, 0.08], waves: 20 },
  liver: { file: 'liver', of: ['liver'], deep: 4, gloss: 1.25, rough: [0.1, 0.16, 0.06], scale: 14, glass: '#b06e5b', glassMax: 0.65 },
  gallbladder: { file: 'liver', of: ['liver'], deep: 3.5 },
  stomach: { file: 'stomach', of: ['stomach'], deep: 4, kind: 'stomach', gloss: 1.1, rough: [0.2, 0.14, 0.42], scale: 15, glass: '#d59884', glassMax: 0.65 },
  esophagus: { file: 'stomach', of: ['stomach', 'mouth'], deep: 3, kind: 'gut', waves: 9 },
  smallgut: { file: 'gut', of: ['gut'], deep: 4, kind: 'gut', gloss: 1.15, rough: [0.14, 0.14, 0.42], scale: 20, glass: '#d59884', glassMax: 0.65, waves: 60 },
  colon: { file: 'gut', of: ['gut'], deep: 4, kind: 'gut', gloss: 0.95, rough: [0.16, 0.14, 0.34], scale: 17, glass: '#d59884', glassMax: 0.65, waves: 20 },
  heart: { file: 'heart', of: ['heart', 'blood'], deep: 3, kind: 'heart', center: [0.02, 1.245, 0.03], gloss: 1.25, rough: [0.22, 0.24, 0.3], scale: 19 },
  coronary: { file: 'heart', of: ['heart', 'blood'], deep: 3, kind: 'heart', center: [0.02, 1.245, 0.03], gloss: 1.2 },
  cardiacveins: { file: 'heart', of: ['heart', 'blood'], deep: 3, kind: 'heart', center: [0.02, 1.245, 0.03] },
  greatvessels: { file: 'heart', of: ['heart'], deep: 3, waves: 9 },
  arteries: { file: 'blood', of: ['blood'], deep: 2, kind: 'vessel', waves: 34 },
  veins: { file: 'blood', of: ['blood'], deep: 2, kind: 'vessel', waves: 34 },
  pancreas: { file: 'stomach', of: ['pancreas'], deep: 2, rough: [0.3, 0.2, 0.2], scale: 34, waves: 12 },
  kidney: { file: 'kidneys', of: ['kidneys'], deep: 2, gloss: 1.25, rough: [0.12, 0.18, 0.3], scale: 18, vein: '#5d1513' }, kidneyopen: { file: 'kidneys', of: ['kidneys'], deep: 2, rough: [0.14, 0.16, 0.1] }, ureters: { file: 'kidneys', of: ['kidneys'], deep: 2, waves: 30 }, bladder: { file: 'kidneys', of: ['kidneys'], deep: 2 },
  brain: { file: 'brain', of: ['brain'], deep: 1, kind: 'brain', gloss: 0.9, rough: [0.1, 0.1, 0.5], scale: 13, vein: '#8d3634' },
  sclera: { file: 'eyes', of: ['eyes'], deep: 1.5, gloss: 1.8, rough: [0.02, 0.02, 0.1], scale: 30, vein: '#c2564f', glass: '#9fb2bd', glassMax: 0.9 }, retina: { file: 'eyes', of: ['eyes'], deep: 1, waves: 12 }, macula: { file: 'eyes', of: ['eyes'], deep: 1, waves: 12 }, disc: { file: 'eyes', of: ['eyes'], deep: 1 },
  iris: { file: 'eyes', of: ['eyes'], deep: 1, rough: [0.05, 0.05, 0] }, lens: { rough: [0, 0, 0], file: 'eyes', of: ['eyes'], deep: 1.5, glass: '#9dbccb', always: 1 }, cornea: { rough: [0, 0, 0], file: 'eyes', of: ['eyes'], deep: 1.5, glass: '#a5c3d0', always: 1, glassMax: 0.9, gloss: 2 }, pupil: { file: 'eyes', of: ['eyes'], deep: 1, gloss: 0 }, nerve: { file: 'eyes', of: ['eyes'], deep: 1, waves: 26 },
}
const DEEP = {}; for (const p of Object.values(PIECE)) for (const o of p.of) DEEP[o] = Math.max(DEEP[o] ?? 0, p.deep)
/* Where the camera looks for each part: centre, radius, turn and height of the view. */
const VIEW = {
  brain: [[0, 1.565, -0.01], 0.125, 0.75, 1.3], eyes: [[0, 1.54, 0.03], 0.085, 0.5, 1.42], teeth: [[0, 1.485, 0.05], 0.075, 0.35, 1.5], mouth: [[0, 1.45, 0.03], 0.11, 0.55, 1.5], lungs: [[0, 1.26, 0], 0.2, 0.3, 1.5], heart: [[0.02, 1.27, 0.02], 0.125, 0.25, 1.45], blood: [[0, 0.85, 0], 0.88, 0.15, 1.5], liver: [[-0.02, 1.13, 0.02], 0.15, -0.35, 1.45],
  stomach: [[0.03, 1.17, 0.03], 0.17, 0.35, 1.48], pancreas: [[0.01, 1.075, 0.03], 0.1, 0.15, 1.4], kidneys: [[0, 1.02, -0.01], 0.17, 0.25, 1.45], gut: [[0, 0.98, 0.03], 0.19, 0.3, 1.48], muscles: [[0, 1.12, 0], 0.5, 0.4, 1.5], bones: [[0, 0.85, 0], 0.88, 0.4, 1.5], skin: [[0, 1.2, 0], 0.46, 0.4, 1.5],
}
const WHOLE = [[0, 0.9, 0], 0.97, 0.25, 1.5], FULL = ['skin', 'muscles', 'bones', 'blood']

/* The way of a nutrient: swallowed, digested, taken up by the blood, pumped by the heart to where it works. */
const EAT = [[0, 1.478, 0.1], [0, 1.47, 0.05], [0, 1.43, 0.0], [0, 1.36, -0.018], [0.008, 1.24, -0.02], [0.03, 1.185, 0], [0.07, 1.14, 0.04], [0.04, 1.09, 0.06], [-0.01, 1.095, 0.05]]
const TAKE = [[-0.04, 1.06, 0.03], [0, 1.02, 0.03], [0.05, 1.0, 0.05], [0.02, 0.97, 0.06], [-0.03, 0.96, 0.05], [0, 1.0, 0.05]]
const HOME = [[0, 1.07, 0.04], [-0.03, 1.11, 0.035], [-0.015, 1.18, 0.02], [0.01, 1.25, 0.025]]
const OUT = [[0.012, 1.3, 0.03], [0.012, 1.34, 0.0]]
const DOWN = [[0.02, 1.28, -0.03], [0.012, 1.14, 0], [0.008, 1.02, 0.02]]
const arm = (s) => [...OUT, [s * 0.06, 1.37, 0.005], [s * 0.13, 1.345, 0], [s * 0.19, 1.2, 0], [s * 0.225, 1.06, 0.01], [s * 0.26, 0.93, 0.03], [s * 0.29, 0.82, 0.05]]
const leg = (s) => [...OUT, ...DOWN, [s * 0.03, 0.95, 0.02], [s * 0.05, 0.84, 0.05], [s * 0.075, 0.65, 0.02], [s * 0.075, 0.46, -0.02], [s * 0.075, 0.25, -0.02], [s * 0.08, 0.07, 0]]
const neck = (s) => [...OUT, [s * 0.02, 1.4, 0.015], [s * 0.034, 1.452, 0.01]]
const to = (...xs) => xs.map((x) => [...EAT, ...TAKE, ...HOME, ...x])
const ROUTE = {
  mouth: [EAT.slice(0, 5)], teeth: [[[0, 1.478, 0.13], [0.012, 1.482, 0.09], [0.026, 1.482, 0.07]], [[0, 1.478, 0.13], [-0.012, 1.48, 0.09], [-0.026, 1.482, 0.07]]], stomach: [EAT], gut: [[...EAT, ...TAKE, [0.09, 0.95, 0.04], [0.09, 1.05, 0.05], [0, 1.07, 0.09], [-0.09, 1.04, 0.05], [-0.09, 0.92, 0.05]]], liver: [[...EAT, ...TAKE, [0, 1.07, 0.04], [-0.03, 1.1, 0.03], [-0.07, 1.13, 0.03]]], heart: to([]),
  lungs: to([[0.05, 1.29, 0], [0.09, 1.25, 0.01]], [[-0.05, 1.29, 0], [-0.09, 1.25, 0.01]]), brain: to([...neck(1), [0.022, 1.51, 0.01], [0.03, 1.58, 0]], [...neck(-1), [-0.022, 1.51, 0.01], [-0.03, 1.58, 0]]), eyes: to([...neck(1), [0.022, 1.51, 0.01], [0.031, 1.543, 0.05]], [...neck(-1), [-0.022, 1.51, 0.01], [-0.031, 1.543, 0.05]]),
  kidneys: to([...OUT, ...DOWN, [0.05, 1.07, -0.02]], [...OUT, ...DOWN, [-0.05, 1.055, -0.02]]), pancreas: to([...OUT, [0.02, 1.28, -0.03], [0.008, 1.11, 0.02], [0.03, 1.09, 0.035]]), blood: to(arm(1), arm(-1), leg(1), leg(-1), neck(1)), muscles: to(arm(1), arm(-1), leg(1), leg(-1)), bones: to(arm(1), arm(-1), leg(1), leg(-1)), skin: to(arm(1), arm(-1), leg(1), leg(-1), neck(-1)),
}
const HARM = '#d9371a', LOW = '#8b98a3', WAY = ['esophagus', 'stomach', 'smallgut', 'liver', 'heart', 'arteries']

function targets(piece, scene, focus, effect, tour, way) {
  const parts = scene?.parts ?? [], isSkin = piece.of[0] === 'skin'
  const active = piece.of.some((p) => parts.includes(p)), near = !active && piece.with?.some((p) => parts.includes(p))
  const on = active && (focus ? piece.of.includes(focus) : true), t = { show: active || near || isSkin ? 1 : 0, glass: 0, glow: 0, act: 0, tint: 0, fade: 0, half: 0 }
  const inner = parts.some((p) => DEEP[p] < piece.deep)
  if (near) t.glass = parts.includes('teeth') ? 0 : 1
  else if (isSkin) t.glass = !parts.length || (active && (focus ? on : parts.length === 1)) ? 0 : 1
  else if (active && focus && !on && piece.deep > DEEP[focus]) t.glass = 1
  if (piece.of[0] === 'muscles' && active && inner && !t.glass) piece.left ? (t.show = 0) : (t.half = 1) // one side shows the muscles, the other side what lies below
  if (piece.of[0] === 'sclera' || piece === PIECE.sclera) t.glass = active && (tour || effect !== 'intro') ? 0.32 : 0
  if (piece.always) t.glass = 1
  if (on) {
    const good = effect === 'benefit'
    t.glow = !focus ? 0.25 : good ? 0.6 : effect === 'info' || effect === 'intro' ? 0.3 : effect === 'harm' ? 0.75 : 0
    t.act = good ? 1 : effect === 'low' ? 0.12 : 0.55; t.tint = effect === 'harm' && focus ? 0.42 : 0; t.fade = effect === 'low' && focus ? 1 : 0
  }
  if (focus && (active || near) && !on && piece.deep < DEEP[focus]) t.show = 0 // nothing may show through the layer that is being explained
  if (isSkin) t.glow *= 0.5 // real skin gets a healthy warmth, it does not shine
  if (piece.cloth) t.glow = t.tint = 0
  if (way && isSkin) { t.glass = 1; t.glow = t.tint = 0 }
  if (way === 2 && !(active && on)) { t.show = 1; t.glass = 0.5; t.glow = 0.35; t.act = 1 }
  return t
}

function Piece({ name, want }) {
  const node = useGLTF(url(PIECE[name].file), false).nodes[name]
  return node ? <Tissue name={name} node={node} want={want} /> : null
}
function Tissue({ name, node, want }) {
  const p = PIECE[name], ref = useRef(), front = useRef()
  const mat = useMemo(() => {
    const g = node.geometry; g.computeBoundingBox(); const s = node.scale.x, y = node.position.y
    return flesh({ ...p, map: node.material.map, fine: graphics() === 'gpu', span: p.of[0] === 'skin' ? [0, 1.66] : [y + g.boundingBox.min.y * s, (g.boundingBox.max.y - g.boundingBox.min.y) * s] })
  }, [node, p])
  const first = useMemo(() => (name === 'skin' || name === 'shorts' ? cover(mat) : null), [mat, name])
  useEffect(() => () => { mat.dispose(); first?.dispose() }, [mat, first])
  useFrame((_, dt) => {
    const t = want.current[name], u = mat.uniforms, d = Math.min(dt, 0.25), go = (x, v, k) => { u[x].value += (v - u[x].value) * (1 - Math.exp(-k * d)) }
    if (!t) return
    u.uShow.value = Math.max(0, Math.min(1, u.uShow.value + Math.sign(t.show - u.uShow.value) * d * (t.show ? 0.75 : 1.5)))
    go('uGlass', t.glass, 3); go('uGlow', t.glow, 2.5); go('uAct', t.act, 2); go('uTint', t.tint, 1.6); go('uFade', t.fade, 1.6)
    u.uHalf.value = t.half; u.uColor.value.lerp(t.color, 1 - Math.exp(-3 * d)); u.uSwell.value = p.kind === 'heart' ? life.uBeat.early : p.kind === 'stomach' ? t.tint * 1.6 : 0
    if (Math.abs(t.show - u.uShow.value) + Math.abs(t.glass - u.uGlass.value) > 0.01) keepMoving()
    const m = ref.current; m.visible = u.uShow.value > 0.001 && !(p.face && u.uGlass.value > 0.97)
    const solid = u.uGlass.value < 0.02; m.renderOrder = solid ? 0 : p.deep * 10; mat.transparent = !solid || u.uShow.value < 0.995 || name === 'hair'; mat.depthWrite = name !== 'hair' && u.uGlass.value < 0.5; if (front.current) front.current.visible = m.visible && !solid
  })
  const at = { geometry: node.geometry, position: node.position, scale: node.scale, frustumCulled: false }
  return <>{first && <mesh ref={front} {...at} material={first} renderOrder={88} />}<mesh ref={ref} {...at} material={mat} /></>
}

/** Small beads of the nutrient that travel along the route to the part being explained. */
function Flow({ parts, color, strength }) {
  const N = 320, ref = useRef(), level = useRef(0)
  const curves = useMemo(() => { const seen = []; for (const p of parts) for (const r of ROUTE[p] ?? []) seen.push(new THREE.CatmullRomCurve3(r.map((x) => new THREE.Vector3(...x)))); const c = seen.slice(0, 10), length = c.reduce((n, x) => n + x.getLength(), 0); return Object.assign(c.map((x) => x.getSpacedPoints(160)), { n: Math.min(320, Math.round(40 + 120 * length)) }) }, [parts])
  const { geo, mat, seed } = useMemo(() => {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('size', new THREE.BufferAttribute(new Float32Array(N), 1))
    const r = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x) }
    return { geo: g, seed: Array.from({ length: N }, (_, i) => [i / N, r(i, 1), r(i, 2) - 0.5, r(i, 3) - 0.5, r(i, 4) - 0.5]), mat: new THREE.ShaderMaterial({
      transparent: true, depthTest: false, depthWrite: false, uniforms: { uColor: { value: new THREE.Color() }, uK: { value: 1 }, uPx: { value: 500 } },
      vertexShader: 'attribute float size; uniform float uPx; varying float vS; void main(){ vS = size; vec4 m = modelViewMatrix * vec4(position,1.); gl_Position = projectionMatrix * m; gl_PointSize = clamp(uPx * .0052 * size / -m.z, 1.6, 13.); }',
      fragmentShader: 'uniform vec3 uColor; uniform float uK; varying float vS; void main(){ vec2 q = gl_PointCoord * 2. - 1.; float d = dot(q, q); if (d > 1.) discard; float z = sqrt(1. - d), l = .7 + .45 * max(dot(vec3(q.x, -q.y, z), vec3(-.45, .6, .66)), 0.); gl_FragColor = vec4(sqrt(uColor * l * .9), smoothstep(1., .35, d) * uK * min(vS * 1.15, .94)); }' }) }
  }, [])
  useEffect(() => () => { geo.dispose(); mat.dispose() }, [geo, mat])
  useFrame(({ gl }, dt) => {
    level.current += (strength - level.current) * (1 - Math.exp(-2 * Math.min(dt, 0.25))); ref.current.visible = level.current > 0.02 && curves.length > 0; if (ref.current.visible && !strength) keepMoving()
    if (!ref.current.visible) return
    geo.setDrawRange(0, curves.n); mat.uniforms.uColor.value.set(color); mat.uniforms.uK.value = level.current; mat.uniforms.uPx.value = gl.domElement.height * 1.6
    const pos = geo.attributes.position, size = geo.attributes.size, t = life.uTime.value
    for (let i = 0; i < curves.n; i++) {
      const [o, r, x, y, z] = seed[i], c = curves[i % curves.length], u = (o + t * (0.045 + 0.02 * r)) % 1, k = u * 159, a = c[Math.floor(k)], b = c[Math.min(159, Math.floor(k) + 1)], m = k % 1, w = 0.006 + 0.012 * u * u
      pos.setXYZ(i, a.x + (b.x - a.x) * m + x * w, a.y + (b.y - a.y) * m + y * w, a.z + (b.z - a.z) * m + z * w); size.setX(i, (0.5 + r) * Math.min(1, u * 14, (1 - u) * 9))
    }
    pos.needsUpdate = size.needsUpdate = true
  })
  return <points ref={ref} geometry={geo} material={mat} renderOrder={200} frustumCulled={false} />
}

/** Where the feet stand: the soft shadow on the studio paper. */
function Ground() {
  const mat = useMemo(() => new THREE.ShaderMaterial({ transparent: true, depthWrite: false, vertexShader: 'varying vec2 q; void main() { q = position.xy; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec2 q; float f(vec2 c, vec2 r) { vec2 d = (q - c) / r; return exp(-dot(d, d)); } void main() { float a = .62 * f(vec2(-.085, -.05), vec2(.062, .12)) + .62 * f(vec2(.085, -.05), vec2(.062, .12)) + .34 * f(vec2(.05, .0), vec2(.34, .2)) + .2 * f(vec2(.16, .04), vec2(.6, .3)); gl_FragColor = vec4(.10, .19, .24, min(a, .8)); }' }), [])
  useEffect(() => () => mat.dispose(), [mat])
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.001, 0]} material={mat} renderOrder={-5}><planeGeometry args={[3, 2]} /></mesh>
}

const mixed = (a, b, t) => a + (b - a) * t, soft = (a, b, x) => { const t = Math.min(1, Math.max(0, (x - a) / (b - a))); return t * t * (3 - 2 * t) }
/** The camera. ride: it first follows the food from the mouth to the part that is explained. lift: height of the card that lies over the picture; the camera looks at the free space above it. */
function Camera({ scene, focus, ride, onArrive, lift, tour }) {
  const cam = useRef(), held = useRef(false), base = useRef(0.25), trip = useRef(null), up = useRef(0), size = useThree((s) => s.size), aspect = size.width / size.height
  useEffect(() => {
    const c = cam.current; if (!c) return
    let v = WHOLE
    if (focus) v = VIEW[focus]
    else if (scene?.parts.length && !scene.parts.some((p) => FULL.includes(p))) {
      const b = new THREE.Box3(); for (const p of scene.parts) { const [q, r] = VIEW[p]; b.expandByPoint(new THREE.Vector3(q[0] - r * 0.7, q[1] - r * 0.85, q[2])); b.expandByPoint(new THREE.Vector3(q[0] + r * 0.7, q[1] + r * 0.85, q[2])) }
      const q = b.getCenter(new THREE.Vector3()), r = Math.max(b.getSize(new THREE.Vector3()).length() / 2, 0.1); v = [[q.x, q.y, q.z], r * 1.08, 0.3, 1.48]
    }
    const [q, r, az, pol] = v, wide = r > 0.6 ? 2.1 : 1.05, free = 1 - (lift?.current ?? 0) / size.height, dist = (r * 1.06) / Math.sin((c.camera.fov * Math.PI) / 360) / Math.min(free, aspect * wide)
    const turns = Math.round((c.azimuthAngle - az) / (2 * Math.PI)) * 2 * Math.PI; base.current = az + turns; held.current = false
    if (focus && ride && ROUTE[focus]?.length && !calm()) { trip.current = { t: 0, line: new THREE.CatmullRomCurve3(ROUTE[focus][0].map((x) => new THREE.Vector3(...x))), q, dist, pol, az: base.current }; c.setTarget(0, 1.46, 0.04, true); c.dollyTo(0.95 / Math.min(1, aspect * 1.05), true); c.rotateTo(0.55 + turns, 1.5, true); c.setFocalOffset(0, 0, 0, true); return }
    trip.current = null; c.setTarget(...q, true); c.dollyTo(dist, true); c.rotateTo(base.current, pol, true); c.setFocalOffset(r > 0.6 && aspect < 1.1 ? -0.13 : 0, 0, 0, true)
  }, [scene, focus, aspect, ride, tour]) // eslint-disable-line react-hooks/exhaustive-deps
  useFrame(({ camera }, dt) => {
    const c = cam.current, w = trip.current; if (!c) return
    const aim = (lift?.current ?? 0) / 2, d = aim - up.current
    if (Math.abs(d) > 0.3) { up.current += d * (1 - Math.exp(-3.2 * Math.min(dt, 0.1))); keepMoving() } else up.current = aim
    if (up.current) camera.setViewOffset(size.width, size.height, 0, up.current, size.width, size.height); else if (camera.view?.enabled) camera.clearViewOffset()
    if (w) {
      w.t = Math.min(1, w.t + Math.min(dt, 0.1) / 5.2); const u = soft(0.17, 1, w.t), p = w.line.getPointAt(u), near = 0.78 / Math.min(1, aspect * 1.05), end = soft(0.72, 1, w.t)
      if (w.t > 0.17) { c.setTarget(mixed(p.x * 0.55, w.q[0], end), mixed(p.y, w.q[1], end), mixed(p.z * 0.5, w.q[2], end), true); c.dollyTo(mixed(near, w.dist, end), true); c.rotateTo(w.az + 0.34 * Math.cos(u * 4.2) * (1 - end), mixed(1.48, w.pol, end), true) }
      if (w.t >= 1) { trip.current = null; onArrive?.() }
      return
    }
    if (scene && !held.current) c.rotateAzimuthTo(base.current + Math.sin(life.uTime.value * 0.22) * (focus ? 0.28 : 0.4), true)
  })
  return <CameraControls ref={cam} makeDefault minDistance={0.18} maxDistance={6} smoothTime={0.75} draggingSmoothTime={0.15} onStart={() => { held.current = true; if (trip.current) { trip.current = null; onArrive?.() } }} />
}

/** The body of the assistant. Without a scene it is an ordinary person; a scene turns the skin into a thin film and brings its parts into view, all together, and `step` explains one of them. */
export default function Body3D({ scene, step, tour = false, food = null, lift }) {
  const s = step ?? null, focus = s && s.effect !== 'intro' ? s.part : null, effect = s?.effect ?? 'intro', want = useRef({}), used = useRef(new Set(['skin', 'eyeballs', 'hair', 'shorts']))
  const subject = scene?.subject, good = subject?.color ?? '#2f9a5c', meal = subject?.type === 'food', gl = useThree((x) => x.gl), invalidate = useThree((x) => x.invalidate)
  // the first part of an explanation begins with the way of the food through the body
  const rode = useRef(null), [way, setWay] = useState(false), ride = !!focus && meal && rode.current !== scene
  useEffect(() => { if (focus && meal && rode.current !== scene && !calm()) setWay(true); if (!focus) setWay(false) }, [focus, meal, scene])
  const arrive = () => { rode.current = scene; setWay(false) }
  for (const [k, p] of Object.entries(PIECE)) if (p.of.concat(p.with ?? []).some((x) => scene?.parts.includes(x)) || (meal && WAY.includes(k))) used.current.add(k)
  useMemo(() => {
    const color = new THREE.Color(effect === 'harm' ? (focus === 'skin' ? '#ff9417' : HARM) : effect === 'low' ? LOW : good)
    want.current = Object.fromEntries(Object.entries(PIECE).map(([k, p]) => [k, { ...targets(p, scene, focus, effect, tour, way && (WAY.includes(k) ? 2 : 1)), color }]))
  }, [scene, focus, effect, good, tour, way])
  const uneven = (effect === 'harm' || effect === 'low') && focus === 'heart'
  // he looks where the hand of the viewer is; only when nothing is being explained
  const look = useRef([0, 0]), idle = !scene && graphics() === 'gpu' && !calm()
  useEffect(() => {
    if (!idle) { look.current = [0, 0]; return }
    const f = (e) => { const r = gl.domElement.getBoundingClientRect(), x = (e.clientX - (r.left + r.width / 2)) / innerWidth, y = (e.clientY - (r.top + r.height * 0.16)) / innerHeight; look.current = [Math.max(-0.62, Math.min(0.62, x * 1.15 - 0.1)), Math.max(-0.16, Math.min(0.24, y * 0.34))]; invalidate() }
    window.addEventListener('pointermove', f, { passive: true }); return () => window.removeEventListener('pointermove', f)
  }, [idle, gl, invalidate])
  useFrame((_, dt) => {
    const d = Math.min(dt, 0.25), t = (life.uTime.value += d), p = (t * (uneven ? 1.75 : 1.15) + (uneven ? 0.22 * Math.sin(t * 2.9) : 0)) % 1, b = (x, c, w) => Math.exp(-(((x - c) / w) ** 2))
    life.uBeat.value = b(p, 0.3, 0.1) - 0.25 * b(p, 0.55, 0.12); life.uBeat.early = b(p, 0.14, 0.07) * 0.7; life.uBreath.value = 0.5 - 0.5 * Math.cos(t * 1.35)
    const l = life.uLook.value, [x, y] = look.current, k = 1 - Math.exp(-3.4 * d); l.x += ((idle ? x + 0.05 * Math.sin(t * 0.31) : 0) - l.x) * k; l.y += ((idle ? y + 0.018 * Math.sin(t * 0.47) : 0) - l.y) * k; l.z += ((idle ? 0.0035 * Math.sin(t * 0.38) : 0) - l.z) * k
  })
  const flow = useMemo(() => (focus ? [focus] : scene?.parts ?? []), [focus, scene])
  return (
    <>
      <Camera scene={scene} focus={focus} ride={ride} onArrive={arrive} lift={lift} tour={tour} />
      <Ground />
      {[...used.current].map((k) => <Suspense key={k} fallback={null}><Piece name={k} want={want} /></Suspense>)}
      <Flow parts={flow} color={effect === 'harm' ? HARM : good} strength={(!scene ? 0 : effect === 'low' ? 0.15 : focus ? 1 : 0.55) * (flow.every((p) => p === 'skin') ? 0.45 : 1)} />
      {(food || meal) && <Table food={meal ? subject.id : scene ? null : food} eaten={!!focus} lift={lift} />}
    </>
  )
}
useGLTF.preload(url('skin'), false)
