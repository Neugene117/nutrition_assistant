import { useLayoutEffect, useMemo, useRef } from 'react'
import { Clone, useGLTF } from '@react-three/drei'
import * as THREE from 'three'

const url = (m) => `/models/food/${m}.glb`

// The free models use a pastel palette. Mint greens become leaf green and other colours get a little richer.
const tuned = new WeakSet()
function enrich(scene) {
  if (tuned.has(scene)) return
  tuned.add(scene)
  const h = {}, seen = new Set()
  scene.traverse((o) => {
    if (!o.isMesh) return
    for (const m of [].concat(o.material)) {
      if (!m.color || seen.has(m)) continue
      seen.add(m); m.color.getHSL(h)
      const mint = h.h > 0.36 && h.h < 0.52 && h.s > 0.12
      m.color.setHSL(mint ? 0.27 + (h.h - 0.36) * 0.35 : h.h, h.s < 0.08 ? h.s : Math.min(h.s * 1.45, 0.92), h.s < 0.08 ? h.l : h.l * (mint ? 0.8 : 0.86))
      m.roughness = 0.65; m.metalness = 0
    }
  })
}

/** A GLB model centred on the origin and scaled so its largest side is 1. */
function Glb({ name }) {
  const { scene } = useGLTF(url(name), false)
  const { s, p } = useMemo(() => {
    enrich(scene)
    const b = new THREE.Box3().setFromObject(scene), size = b.getSize(new THREE.Vector3()), c = b.getCenter(new THREE.Vector3())
    const s = 1 / Math.max(size.x, size.y, size.z)
    return { s, p: [-c.x * s, -b.min.y * s, -c.z * s] }
  }, [scene])
  return <group position={p} scale={s}><Clone object={scene} castShadow /></group>
}

// What fills the bowl: [piece shape xyz, pieces, dome height]. Colours come from the food table.
const PIECES = {
  white_rice: [[0.012, 0.012, 0.032], 900], brown_rice: [[0.012, 0.012, 0.032], 900], quinoa: [[0.016, 0.016, 0.016], 900], millet: [[0.014, 0.014, 0.014], 1000], sorghum: [[0.02, 0.02, 0.02], 700], chia: [[0.011, 0.011, 0.013], 1200], sugar: [[0.01, 0.01, 0.01], 1300],
  pasta: [[0.016, 0.016, 0.13], 260], kidney_beans: [[0.03, 0.026, 0.055], 260], black_beans: [[0.026, 0.022, 0.044], 320], lentils: [[0.03, 0.013, 0.03], 460], chickpeas: [[0.042, 0.042, 0.046], 200], soybeans: [[0.032, 0.03, 0.038], 300], green_peas: [[0.036, 0.036, 0.036], 260],
  peanuts: [[0.032, 0.032, 0.055], 230], almonds: [[0.034, 0.02, 0.062], 210], cashews: [[0.03, 0.026, 0.062], 210], sunflower_seeds: [[0.02, 0.01, 0.045], 520], pumpkin_seeds: [[0.028, 0.01, 0.05], 420], shrimp: [[0.04, 0.034, 0.085], 90],
}
const seeded = (n) => () => { n = (n * 16807) % 2147483647; return n / 2147483647 }

function Bowl({ id, color }) {
  const spec = PIECES[id], ref = useRef(), n = spec?.[1] ?? 0
  useLayoutEffect(() => {
    if (!ref.current) return
    const r = seeded(id.length * 977 + 11), o = new THREE.Object3D(), c = new THREE.Color(), [sx, sy, sz] = spec[0]
    for (let i = 0; i < n; i++) {
      const a = r() * Math.PI * 2, d = Math.sqrt(r()) * 0.39
      o.position.set(Math.cos(a) * d, 0.345 + 0.135 * (1 - (d / 0.39) ** 2) - r() * 0.02, Math.sin(a) * d)
      o.rotation.set((r() - 0.5) * 1.1, r() * 6.3, (r() - 0.5) * 1.1); o.scale.set(sx, sy, sz); o.updateMatrix()
      ref.current.setMatrixAt(i, o.matrix); ref.current.setColorAt(i, c.set(color).offsetHSL((r() - 0.5) * 0.015, 0, (r() - 0.45) * 0.16))
    }
    ref.current.instanceMatrix.needsUpdate = true; ref.current.instanceColor.needsUpdate = true
  }, [id, color, n, spec])
  const dish = useMemo(() => new THREE.LatheGeometry([[0, 0], [0.2, 0], [0.2, 0.03], [0.36, 0.13], [0.47, 0.32], [0.5, 0.4], [0.475, 0.4], [0.44, 0.31], [0.33, 0.15], [0, 0.07]].map(([x, y]) => new THREE.Vector2(x, y)), 48), [])
  return (
    <group>
      <mesh geometry={dish} castShadow><meshStandardMaterial color="#e9eef0" roughness={0.35} side={THREE.DoubleSide} /></mesh>
      <mesh position={[0, 0.33, 0]} scale={[1, spec ? 0.32 : 0.12, 1]}><sphereGeometry args={[0.405, 40, 20, 0, Math.PI * 2, 0, Math.PI / 2]} /><meshStandardMaterial color={color} roughness={spec ? 0.9 : 0.4} /></mesh>
      {spec && <instancedMesh key={id} ref={ref} args={[undefined, undefined, n]}><sphereGeometry args={[1, 8, 6]} /><meshStandardMaterial roughness={0.6} /></instancedMesh>}
    </group>
  )
}

/** Foods without a ready-made model are built from simple shapes. */
function lumpy(geo, amount, seed, freq = 5) {
  const p = geo.attributes.position, v = new THREE.Vector3()
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i)
    const n = Math.sin(v.x * freq + seed) * Math.cos(v.y * freq * 1.3 + seed) + Math.sin(v.z * freq * 0.9 - seed)
    v.multiplyScalar(1 + n * amount); p.setXYZ(i, v.x, v.y, v.z)
  }
  geo.computeVertexNormals(); return geo
}
function Root({ color, r = 0.2, len = 0.62, lump = 0.06, taper = 0.55, rough = 0.85, tilt = 0.12 }) {
  const geo = useMemo(() => {
    const pts = []; for (let i = 0; i <= 28; i++) { const t = i / 28; pts.push(new THREE.Vector2(r * Math.sin(Math.PI * t) ** taper * (1 - 0.25 * t) + 0.0001, (t - 0.5) * len * 1.5)) }
    return lumpy(new THREE.LatheGeometry(pts, 36), lump, len * 7)
  }, [r, len, lump, taper])
  return <mesh geometry={geo} rotation={[0, 0, Math.PI / 2 - tilt]} position={[0, r * 0.95, 0]} castShadow><meshStandardMaterial color={color} roughness={rough} side={THREE.DoubleSide} /></mesh>
}
function Half({ color, inside, seeds, r = 0.34 }) {
  return (
    <group rotation={[0.85, 0, 0]} position={[0, r * 0.7, 0]}>
      <mesh castShadow scale={[1, 0.9, 1.2]}><sphereGeometry args={[r, 36, 18, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color={color} side={THREE.DoubleSide} roughness={0.6} /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} scale={[1, 1.2, 1]}><circleGeometry args={[r, 36]} /><meshStandardMaterial color="#f6ead2" /></mesh>
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} scale={[1, 1.2, 1]}><circleGeometry args={[r * 0.86, 36]} /><meshStandardMaterial color={inside} roughness={0.4} /></mesh>
      {Array.from({ length: 26 }, (_, i) => { const a = i * 2.4, d = Math.sqrt(i / 26) * r * seeds.spread; return <mesh key={i} position={[Math.cos(a) * d, 0.012, Math.sin(a) * d * 1.2]} scale={[1, 0.7, 1.4]}><sphereGeometry args={[0.019, 10, 8]} /><meshStandardMaterial color={seeds.color} roughness={0.35} /></mesh> })}
    </group>
  )
}
function pearShape() {
  const p = new THREE.Shape() // drawn in x / -z, wide end towards the viewer
  p.moveTo(0, 0.36); p.bezierCurveTo(0.1, 0.36, 0.1, 0.2, 0.17, 0.06); p.bezierCurveTo(0.27, -0.14, 0.16, -0.31, 0, -0.31); p.bezierCurveTo(-0.16, -0.31, -0.27, -0.14, -0.17, 0.06); p.bezierCurveTo(-0.1, 0.2, -0.1, 0.36, 0, 0.36)
  return p
}
function Shapes({ kind, id, color }) {
  if (id === 'papaya') return <group><group position={[-0.17, 0, 0.12]}><Half color={color} inside="#f3703a" seeds={{ color: '#26221f', spread: 0.5 }} r={0.3} /></group><group position={[0.18, 0, -0.18]}><Root color="#d79a2e" r={0.2} len={0.46} lump={0.01} taper={0.6} rough={0.5} /></group></group>
  if (kind === 'avocado') return <group rotation={[0.95, 0, 0]} position={[0, 0.2, 0]}>{[[-0.24, 0.12, true], [0.25, -0.12, false]].map(([x, a, pit]) => <group key={x} position={[x, 0, 0]} rotation={[0, a, 0]}>
    {[['#33402a', 1, 0], ['#a8c258', 0.92, 0.012], ['#eef0a6', 0.76, 0.02]].map(([c, k, y]) => <group key={c} position={[0, y, 0]} scale={[k, y ? 0.06 : 1, k]}><mesh position={[0, 0, 0.09]} scale={[1, 0.8, 1.05]}><sphereGeometry args={[0.215, 32, 16, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color={c} side={THREE.DoubleSide} roughness={0.7} /></mesh><mesh position={[0, 0, 0]} rotation={[-Math.PI / 2, 0, 0]}><shapeGeometry args={[pearShape(), 32]} /><meshStandardMaterial color={c} side={THREE.DoubleSide} roughness={0.7} /></mesh></group>)}
    {pit ? <mesh position={[0, 0.03, 0.1]} castShadow><sphereGeometry args={[0.095, 24, 18]} /><meshStandardMaterial color="#7a4a26" roughness={0.4} /></mesh> : <mesh position={[0, 0.026, 0.1]} rotation={[-Math.PI / 2, 0, 0]}><circleGeometry args={[0.092, 28]} /><meshStandardMaterial color="#c9cf74" /></mesh>}
  </group>)}</group>
  if (kind === 'egg') return <group>{[[-0.27, 0.12], [0.14, 0.24]].map(([x, z], i) => <group key={i} position={[x, 0.19, z]} rotation={[0.9, 0, i ? -0.25 : 0.2]}><mesh scale={[1, 1, 1.28]} castShadow><sphereGeometry args={[0.2, 36, 18, 0, Math.PI * 2, Math.PI / 2, Math.PI / 2]} /><meshStandardMaterial color="#fffdf6" side={THREE.DoubleSide} roughness={0.4} /></mesh><mesh rotation={[-Math.PI / 2, 0, 0]} scale={[1, 1.28, 1]}><circleGeometry args={[0.2, 40]} /><meshStandardMaterial color="#fffdf6" roughness={0.4} /></mesh><mesh position={[0, 0.002, 0.03]} scale={[1, 0.28, 1]}><sphereGeometry args={[0.115, 32, 16]} /><meshStandardMaterial color="#f5b32b" roughness={0.6} /></mesh></group>)}<mesh position={[0, 0.21, -0.26]} rotation={[0, 0, Math.PI / 2 - 0.12]} scale={[0.21, 0.28, 0.21]} castShadow><sphereGeometry args={[1, 36, 24]} /><meshStandardMaterial color="#d9a273" roughness={0.6} /></mesh></group>
  if (kind === 'guava') return <group><group position={[-0.16, 0, 0.12]}><Half color={color} inside="#f08a8f" seeds={{ color: '#f3dcb4', spread: 0.45 }} r={0.28} /></group><mesh position={[0.24, 0.25, -0.18]} scale={[1, 1.12, 1]} castShadow><sphereGeometry args={[0.24, 32, 24]} /><meshStandardMaterial color={color} roughness={0.6} /></mesh></group>
  if (kind === 'fillet') return <group rotation={[0.25, 0.35, 0]} position={[0, 0.06, 0]}><mesh scale={[0.46, 0.12, 0.24]} position={[0, 0.12, 0]} castShadow><sphereGeometry args={[1, 40, 24]} /><meshStandardMaterial color={color} roughness={0.45} /></mesh>{[-0.28, -0.14, 0, 0.14, 0.28].map((x) => { const k = Math.sqrt(1 - (x / 0.46) ** 2); return <mesh key={x} position={[x, 0.12, 0]} rotation={[0, Math.PI / 2 + 0.25, 0]} scale={[0.243 * k, 0.123 * k, 1]}><torusGeometry args={[1, 0.018, 8, 48]} /><meshStandardMaterial color="#fbd9c6" /></mesh> })}</group>
  if (kind === 'mango') return <group><Root color={color} r={0.27} len={0.46} lump={0.015} taper={0.62} rough={0.45} /><mesh position={[0.35, 0.36, 0]} rotation={[0, 0, -1]}><cylinderGeometry args={[0.012, 0.018, 0.09, 8]} /><meshStandardMaterial color="#5a4327" /></mesh></group>
  if (kind === 'passion') return <group><group position={[-0.15, 0, 0.1]}><Half color={color} inside="#e8a01f" seeds={{ color: '#2a2320', spread: 0.72 }} r={0.27} /></group><mesh position={[0.24, 0.23, -0.16]} castShadow><sphereGeometry args={[0.23, 32, 24]} /><meshStandardMaterial color={color} roughness={0.55} /></mesh></group>
  if (kind === 'cucumber') return <group><group position={[0, 0, -0.13]}><Root color={color} r={0.12} len={0.64} lump={0.02} taper={0.28} rough={0.45} /></group>{[-0.2, 0.02, 0.24].map((x, i) => <group key={x} position={[x, 0.03 + i * 0.012, 0.16]} rotation={[0.12 * i, 0, 0.1]}><mesh castShadow><cylinderGeometry args={[0.115, 0.115, 0.035, 32]} /><meshStandardMaterial color={color} /></mesh><mesh position={[0, 0.019, 0]}><cylinderGeometry args={[0.102, 0.102, 0.002, 32]} /><meshStandardMaterial color="#dcecb4" /></mesh></group>)}</group>
  if (kind === 'okra') return <group>{[-0.17, 0, 0.17].map((z, i) => <group key={z} position={[i * 0.04, 0, z]} rotation={[0, 0.25 * (i - 1), 0]}><mesh rotation={[0, 0, Math.PI / 2]} position={[0, 0.07, 0]} castShadow><coneGeometry args={[0.075, 0.68, 6]} /><meshStandardMaterial color={color} flatShading roughness={0.7} /></mesh><mesh rotation={[0, 0, Math.PI / 2]} position={[0.36, 0.07, 0]}><cylinderGeometry args={[0.07, 0.035, 0.07, 6]} /><meshStandardMaterial color="#8caf5a" flatShading /></mesh></group>)}</group>
  if (kind === 'potato') return <group>{[[-0.18, 0, 0.1, 0.2], [0.2, 0.5, 0.06, 0.17], [0.02, 1.4, -0.22, 0.18]].map(([x, a, z, r], i) => <group key={i} position={[x, 0, z]} rotation={[0, a, 0]}><Root color={color} r={r} len={0.26} lump={0.05} taper={0.5} tilt={0.05} /></group>)}</group>
  const long = kind === 'cassava'
  return <group>{[[-0.02, 0.15, 0.14], [0.04, -0.25, -0.14]].map(([x, a, z], i) => <group key={i} position={[x, 0, z]} rotation={[0, a, 0]}><Root color={color} r={long ? 0.12 : 0.15} len={long ? 0.66 : 0.54} lump={long ? 0.07 : 0.05} taper={long ? 0.4 : 0.7} /></group>)}</group>
}

/** Any food from the table as a 3D object about one unit wide, standing on y = 0. */
export default function FoodModel({ food, ...props }) {
  const { id, model, color } = food
  return <group {...props}>{model[0] === '@' ? <Shapes kind={model.slice(1)} id={id} color={color} /> : model === 'bowl' ? <Bowl id={id} color={color} /> : <Glb name={model} />}</group>
}
