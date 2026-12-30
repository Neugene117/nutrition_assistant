import { Suspense, useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { CameraControls, useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import FoodModel from './FoodModel'
import { graphics } from './Stage'
import { flesh, life } from './flesh'

const url = (f) => `/models/anatomy/${graphics() === 'gpu' ? '' : 'lite/'}${f}.glb`
/* Every piece of anatomy: its file, the body parts it belongs to, how deep it lies (outer layers turn to glass when something deeper is explained) and how it moves. */
const PIECE = {
  skin: { file: 'skin', of: ['skin'], deep: 9, gloss: 0.35, glassMax: 0.85, waves: 26 },
  shorts: { file: 'skin', of: ['skin'], deep: 9.1, gloss: 0.15, glassMax: 0.85, waves: 26, cloth: true },
  muscles: { file: 'muscles', of: ['muscles'], deep: 8, kind: 'muscle', gloss: 0.75, glass: '#ff9d8c', glassMax: 0.4, waves: 7 },
  musclesleft: { file: 'muscles', of: ['muscles'], left: true, deep: 8, kind: 'muscle', gloss: 0.75, glass: '#ff9d8c', glassMax: 0.4, waves: 7 },
  bones: { file: 'bones', of: ['bones'], with: ['teeth', 'mouth'], deep: 7, kind: 'bone', gloss: 0.3, glass: '#cfe4f2', glassMax: 0.34, waves: 60 },
  teeth: { file: 'bones', of: ['teeth', 'mouth', 'bones'], deep: 5, gloss: 1.3, waves: 9 },
  lungs: { file: 'lungs', of: ['lungs'], deep: 4, kind: 'lungs', center: [0, 1.25, 0], gloss: 0.7, glass: '#ffb7ad', glassMax: 0.6 },
  airways: { file: 'lungs', of: ['lungs'], deep: 3, kind: 'lungs', center: [0, 1.25, 0], waves: 20 },
  liver: { file: 'liver', of: ['liver'], deep: 4, gloss: 1.2, glass: '#e88c74', glassMax: 0.6 },
  gallbladder: { file: 'liver', of: ['liver'], deep: 3.5 },
  stomach: { file: 'stomach', of: ['stomach'], deep: 4, kind: 'stomach', gloss: 1.1, glass: '#ffb59f', glassMax: 0.6 },
  esophagus: { file: 'stomach', of: ['stomach', 'mouth'], deep: 3, kind: 'gut', waves: 9 },
  smallgut: { file: 'gut', of: ['gut'], deep: 4, kind: 'gut', gloss: 1.2, glass: '#ffb59f', glassMax: 0.6, waves: 60 },
  colon: { file: 'gut', of: ['gut'], deep: 4, kind: 'gut', gloss: 1, glass: '#ffb59f', glassMax: 0.6, waves: 20 },
  heart: { file: 'heart', of: ['heart', 'blood'], deep: 3, kind: 'heart', center: [0.02, 1.245, 0.03], gloss: 1.3 },
  coronary: { file: 'heart', of: ['heart', 'blood'], deep: 3, kind: 'heart', center: [0.02, 1.245, 0.03], gloss: 1.2 },
  cardiacveins: { file: 'heart', of: ['heart', 'blood'], deep: 3, kind: 'heart', center: [0.02, 1.245, 0.03] },
  greatvessels: { file: 'heart', of: ['heart'], deep: 3, waves: 9 },
  arteries: { file: 'blood', of: ['blood'], deep: 2, kind: 'vessel', waves: 34 },
  veins: { file: 'blood', of: ['blood'], deep: 2, kind: 'vessel', waves: 34 },
  pancreas: { file: 'stomach', of: ['pancreas'], deep: 2, waves: 12 },
  kidney: { file: 'kidneys', of: ['kidneys'], deep: 2, gloss: 1.3 }, kidneyopen: { file: 'kidneys', of: ['kidneys'], deep: 2 }, ureters: { file: 'kidneys', of: ['kidneys'], deep: 2, waves: 30 }, bladder: { file: 'kidneys', of: ['kidneys'], deep: 2 },
  brain: { file: 'brain', of: ['brain'], deep: 1, kind: 'brain', gloss: 1 },
  sclera: { file: 'eyes', of: ['eyes'], deep: 1.5, gloss: 1.8, glass: '#d8efff', glassMax: 0.8 }, retina: { file: 'eyes', of: ['eyes'], deep: 1, waves: 12 }, macula: { file: 'eyes', of: ['eyes'], deep: 1, waves: 12 }, disc: { file: 'eyes', of: ['eyes'], deep: 1 },
  iris: { file: 'eyes', of: ['eyes'], deep: 1 }, lens: { file: 'eyes', of: ['eyes'], deep: 1.5, glass: '#d8efff', always: 1 }, cornea: { file: 'eyes', of: ['eyes'], deep: 1.5, glass: '#e8f7ff', always: 1, glassMax: 0.9, gloss: 2 }, pupil: { file: 'eyes', of: ['eyes'], deep: 1, gloss: 0 }, nerve: { file: 'eyes', of: ['eyes'], deep: 1, waves: 26 },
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
const HARM = '#ff5a30', LOW = '#7f97ad'

function targets(piece, scene, focus, effect, tour) {
  const parts = scene?.parts ?? [], isSkin = piece.of[0] === 'skin'
  const active = piece.of.some((p) => parts.includes(p)), near = !active && piece.with?.some((p) => parts.includes(p))
  const on = active && (focus ? piece.of.includes(focus) : true), t = { show: active || near || isSkin ? 1 : 0, glass: 0, glow: 0, act: 0, tint: 0, fade: 0, half: 0 }
  const inner = parts.some((p) => DEEP[p] < piece.deep)
  if (near) t.glass = parts.includes('teeth') ? 0 : 1
  else if (isSkin) t.glass = active && (focus ? on : parts.length === 1) ? 0 : 1
  else if (active && focus && !on && piece.deep > DEEP[focus]) t.glass = 1
  if (piece.of[0] === 'muscles' && active && inner && !t.glass) piece.left ? (t.show = 0) : (t.half = 1) // one side shows the muscles, the other side what lies below
  if (piece.of[0] === 'sclera' || piece === PIECE.sclera) t.glass = active && (tour || effect !== 'intro') ? 0.32 : 0
  if (piece.always) t.glass = 1
  if (on) {
    const good = effect === 'benefit'
    t.glow = !focus ? 0.25 : good ? 0.6 : effect === 'info' || effect === 'intro' ? 0.3 : effect === 'harm' ? 0.75 : 0
    t.act = good ? 1 : effect === 'low' ? 0.12 : 0.55; t.tint = effect === 'harm' && focus ? 0.42 : 0; t.fade = effect === 'low' && focus ? 1 : 0
  }
  if (piece.cloth) t.glow = t.tint = 0
  return t
}

function Piece({ name, want }) {
  const node = useGLTF(url(PIECE[name].file), false).nodes[name]
  return node ? <Tissue name={name} node={node} want={want} /> : null
}
function Tissue({ name, node, want }) {
  const p = PIECE[name], ref = useRef()
  const mat = useMemo(() => {
    const g = node.geometry; g.computeBoundingBox(); const s = node.scale.x, y = node.position.y
    return flesh({ ...p, span: [y + g.boundingBox.min.y * s, (g.boundingBox.max.y - g.boundingBox.min.y) * s] })
  }, [node, p])
  useEffect(() => () => mat.dispose(), [mat])
  useFrame((_, dt) => {
    const t = want.current[name], u = mat.uniforms, d = Math.min(dt, 0.25), go = (x, v, k) => { u[x].value += (v - u[x].value) * (1 - Math.exp(-k * d)) }
    if (!t) return
    u.uShow.value = Math.max(0, Math.min(1, u.uShow.value + Math.sign(t.show - u.uShow.value) * d * (t.show ? 0.75 : 1.5)))
    go('uGlass', t.glass, 3); go('uGlow', t.glow, 2.5); go('uAct', t.act, 2); go('uTint', t.tint, 1.6); go('uFade', t.fade, 1.6)
    u.uHalf.value = t.half; u.uColor.value.lerp(t.color, 1 - Math.exp(-3 * d)); u.uSwell.value = p.kind === 'heart' ? life.uBeat.early : p.kind === 'stomach' ? t.tint * 1.6 : 0
    const m = ref.current; m.visible = u.uShow.value > 0.001
    const solid = u.uGlass.value < 0.02; m.renderOrder = solid ? 0 : p.deep * 10; mat.transparent = !solid || u.uShow.value < 0.995; mat.depthWrite = u.uGlass.value < 0.5 || p.of[0] === 'skin'
  })
  return <mesh ref={ref} geometry={node.geometry} material={mat} position={node.position} scale={node.scale} frustumCulled={false} />
}

/** Bright particles of the nutrient that travel along the route to the part being explained. */
function Flow({ parts, color, strength }) {
  const N = 150, ref = useRef(), level = useRef(0)
  const curves = useMemo(() => { const seen = []; for (const p of parts) for (const r of ROUTE[p] ?? []) seen.push(new THREE.CatmullRomCurve3(r.map((x) => new THREE.Vector3(...x)))); const c = seen.slice(0, 10), length = c.reduce((n, x) => n + x.getLength(), 0); return Object.assign(c.map((x) => x.getSpacedPoints(160)), { n: Math.min(150, Math.round(20 + 55 * length)) }) }, [parts])
  const { geo, mat, seed } = useMemo(() => {
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.BufferAttribute(new Float32Array(N * 3), 3)); g.setAttribute('size', new THREE.BufferAttribute(new Float32Array(N), 1))
    const r = (i, k) => { const x = Math.sin(i * 127.1 + k * 311.7) * 43758.5453; return x - Math.floor(x) }
    return { geo: g, seed: Array.from({ length: N }, (_, i) => [i / N, r(i, 1), r(i, 2) - 0.5, r(i, 3) - 0.5, r(i, 4) - 0.5]), mat: new THREE.ShaderMaterial({
      transparent: true, depthTest: false, depthWrite: false, blending: THREE.AdditiveBlending, uniforms: { uColor: { value: new THREE.Color() }, uK: { value: 1 }, uPx: { value: 500 } },
      vertexShader: 'attribute float size; uniform float uPx; varying float vS; void main(){ vS = size; vec4 m = modelViewMatrix * vec4(position,1.); gl_Position = projectionMatrix * m; gl_PointSize = clamp(uPx * .0125 * size / -m.z, 1.5, 26.); }',
      fragmentShader: 'uniform vec3 uColor; uniform float uK; varying float vS; void main(){ float d = 1. - 2. * length(gl_PointCoord - .5); if (d < 0.) discard; d *= d; gl_FragColor = vec4(mix(uColor, vec3(1.), d * .6), d * uK * min(vS, 1.)); }' }) }
  }, [])
  useEffect(() => () => { geo.dispose(); mat.dispose() }, [geo, mat])
  useFrame(({ gl }, dt) => {
    level.current += (strength - level.current) * (1 - Math.exp(-2 * Math.min(dt, 0.25))); ref.current.visible = level.current > 0.02 && curves.length > 0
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

/** The food itself: turns beside the head, then is eaten when the explanation starts. */
function Bite({ food, eaten }) {
  const ref = useRef(), k = useRef(0)
  useFrame((_, dt) => {
    k.current = Math.max(0, Math.min(1, k.current + (eaten ? 1 : -1) * Math.min(dt, 0.25) * 0.55)); const e = k.current * k.current * (3 - 2 * k.current), g = ref.current, t = life.uTime.value
    g.position.set(-0.2 * (1 - e), 1.5 + Math.sin(t * 1.2) * 0.008 * (1 - e) - 0.03 * e, 0.16 - 0.05 * e); g.rotation.y = t * 0.6; g.scale.setScalar(0.17 * (1 - e) + 0.0001); g.visible = e < 0.98
  })
  return <group ref={ref}><group position={[0, -0.3, 0]}><FoodModel food={food} /></group></group>
}

function Camera({ scene, focus }) {
  const cam = useRef(), held = useRef(false), base = useRef(0.25), aspect = useThree((s) => s.size.width / s.size.height)
  useEffect(() => {
    const c = cam.current; if (!c) return
    let v = WHOLE
    if (focus) v = VIEW[focus]
    else if (scene?.parts.length && !scene.parts.some((p) => FULL.includes(p))) {
      const b = new THREE.Box3(); for (const p of scene.parts) { const [q, r] = VIEW[p]; b.expandByPoint(new THREE.Vector3(q[0] - r * 0.7, q[1] - r * 0.85, q[2])); b.expandByPoint(new THREE.Vector3(q[0] + r * 0.7, q[1] + r * 0.85, q[2])) }
      const q = b.getCenter(new THREE.Vector3()), r = Math.max(b.getSize(new THREE.Vector3()).length() / 2, 0.1); v = [[q.x, q.y, q.z], r * 1.08, 0.3, 1.48]
    }
    const [q, r, az, pol] = v, wide = r > 0.6 ? 2.1 : 1.05, dist = (r * 1.06) / Math.sin((c.camera.fov * Math.PI) / 360) / Math.min(1, aspect * wide)
    const turns = Math.round((c.azimuthAngle - az) / (2 * Math.PI)) * 2 * Math.PI; base.current = az + turns; held.current = false
    c.setTarget(...q, true); c.dollyTo(dist, true); c.rotateTo(base.current, pol, true)
  }, [scene, focus, aspect])
  useFrame(() => { const c = cam.current; if (c && !held.current) c.rotateAzimuthTo(base.current + Math.sin(life.uTime.value * 0.22) * (focus ? 0.28 : 0.45), true) })
  return <CameraControls ref={cam} makeDefault minDistance={0.18} maxDistance={6} smoothTime={0.75} draggingSmoothTime={0.15} onStart={() => { held.current = true }} />
}

/** The body of the assistant. Without a scene it is only a glass figure; a scene brings its parts into view, all together, and `step` explains one of them. */
export default function Body3D({ scene, step, tour = false }) {
  const s = step ?? null, focus = s && s.effect !== 'intro' ? s.part : null, effect = s?.effect ?? 'intro', want = useRef({}), used = useRef(new Set(['skin', 'shorts']))
  const subject = scene?.subject, good = subject?.color ?? '#8ef0c6'
  for (const [k, p] of Object.entries(PIECE)) if (p.of.concat(p.with ?? []).some((x) => scene?.parts.includes(x))) used.current.add(k)
  useMemo(() => {
    const color = new THREE.Color(effect === 'harm' ? (focus === 'skin' ? '#ff9417' : HARM) : effect === 'low' ? LOW : good)
    want.current = Object.fromEntries(Object.entries(PIECE).map(([k, p]) => [k, { ...targets(p, scene, focus, effect, tour), color }]))
  }, [scene, focus, effect, good, tour])
  const uneven = (effect === 'harm' || effect === 'low') && focus === 'heart'
  useFrame((_, dt) => {
    const t = (life.uTime.value += Math.min(dt, 0.25)), p = (t * (uneven ? 1.75 : 1.15) + (uneven ? 0.22 * Math.sin(t * 2.9) : 0)) % 1, b = (x, c, w) => Math.exp(-(((x - c) / w) ** 2))
    life.uBeat.value = b(p, 0.3, 0.1) - 0.25 * b(p, 0.55, 0.12); life.uBeat.early = b(p, 0.14, 0.07) * 0.7; life.uBreath.value = 0.5 - 0.5 * Math.cos(t * 1.35)
  })
  const flow = useMemo(() => (focus ? [focus] : scene?.parts ?? []), [focus, scene])
  return (
    <>
      <Camera scene={scene} focus={focus} />
      {[...used.current].map((k) => <Suspense key={k} fallback={null}><Piece name={k} want={want} /></Suspense>)}
      <Flow parts={flow} color={effect === 'harm' ? HARM : good} strength={!scene ? 0 : effect === 'low' ? 0.15 : focus ? 1 : 0.6} />
      {subject?.type === 'food' && <Suspense fallback={null}><Bite key={subject.id} food={subject} eaten={!!focus} /></Suspense>}
    </>
  )
}
useGLTF.preload(url('skin'), false)
