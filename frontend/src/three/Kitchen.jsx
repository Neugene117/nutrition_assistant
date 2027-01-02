import { useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { Html, OrbitControls, useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import FoodModel, { dress } from './FoodModel'
import { keepMoving, PageScroll } from './Stage'

/* The room is built from scans of real furniture (tools/food3d/kitchen.py). One tile of the floor is one metre and one unit here. */
const HEIGHT = { fridge: 1.9, stove: 0.9, counter: 0.9, pantry: 0.93, shelf: 1.0, fruit_stand: 0.7, island: 0.85, table: 0.75, basket: 0.36 }
const NAME = { fruit_stand: 'fruit stand' }
const world = (l, [x, y]) => [x - l.width / 2 + 0.5, 0, y - l.height / 2 + 0.5]

/** A model that is ready for the room, several times if needed. */
function Model({ name, shadow = true, ...props }) {
  const { scene } = useGLTF(`/models/kitchen/${name}.glb`, false)
  const copy = useMemo(() => { const c = dress(scene).clone(); c.traverse((o) => { if (o.isMesh && o.material.name === 'shadow') o.visible = shadow }); return c }, [scene, shadow])
  return <group {...props}><primitive object={copy} /></group>
}

/** A flat mark on one tile, or on a square of tiles. */
function Mark({ at, size = 0.94, color, opacity, open = 0, y = 0.008 }) {
  const shape = useMemo(() => {
    const r = (s, k) => { const h = s / 2, c = Math.min(0.1, h), p = k ? new THREE.Path() : new THREE.Shape(); p.moveTo(-h + c, -h); p.lineTo(h - c, -h); p.quadraticCurveTo(h, -h, h, -h + c); p.lineTo(h, h - c); p.quadraticCurveTo(h, h, h - c, h); p.lineTo(-h + c, h); p.quadraticCurveTo(-h, h, -h, h - c); p.lineTo(-h, -h + c); p.quadraticCurveTo(-h, -h, -h + c, -h); return p }
    const s = r(size); if (open) s.holes.push(r(size - open * 2, true)); return s
  }, [size, open])
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[at[0], y, at[2]]} renderOrder={-0.5}><shapeGeometry args={[shape]} /><meshBasicMaterial color={color} transparent opacity={opacity} depthWrite={false} toneMapped={false} /></mesh>
}

/** What the robot can see from here: a square of tiles that stops at the walls. */
function Sensor({ l, at: [x, y] }) {
  const r = l.sensor_range, a = Math.max(0, x - r), b = Math.min(l.width, x + r + 1), c = Math.max(0, y - r), d = Math.min(l.height, y + r + 1)
  return <mesh rotation={[-Math.PI / 2, 0, 0]} position={[(a + b - l.width) / 2, 0.005, (c + d - l.height) / 2]} scale={[b - a, d - c, 1]} renderOrder={-0.5}><planeGeometry /><meshBasicMaterial color="#ffc933" transparent opacity={0.3} depthWrite={false} toneMapped={false} /></mesh>
}

/** The way ahead, as dots on the floor. */
function Way({ l, path }) {
  const ref = useRef(), dots = useMemo(() => {
    const p = path.map((c) => world(l, c)), out = []
    for (let i = 1; i < p.length; i++) for (const k of i === 1 ? [0.66, 1] : [1 / 3, 2 / 3, 1]) out.push([p[i - 1][0] + (p[i][0] - p[i - 1][0]) * k, p[i - 1][2] + (p[i][2] - p[i - 1][2]) * k])
    return out
  }, [l, path])
  useEffect(() => { const m = new THREE.Matrix4().makeRotationX(-Math.PI / 2); dots.forEach(([x, z], i) => { m.setPosition(x, 0.014, z); ref.current.setMatrixAt(i, m) }); ref.current.count = dots.length; ref.current.instanceMatrix.needsUpdate = true }, [dots])
  return <instancedMesh ref={ref} args={[null, null, 160]} frustumCulled={false}><circleGeometry args={[0.07, 20]} /><meshBasicMaterial color="#000" toneMapped={false} /></instancedMesh>
}

function Robot({ l, frame, speed, carried }) {
  const ref = useRef(), target = useMemo(() => new THREE.Vector3(...world(l, frame.pos)), [frame, l])
  useFrame((_, dt) => {
    const g = ref.current, d = target.clone().sub(g.position), dist = d.length(); dt = Math.min(dt, 0.2)
    if (dist > 2.5) { g.position.copy(target); return } // jumped by the slider
    if (dist < 0.004) return
    keepMoving(); const a = Math.atan2(d.x, d.z), turn = THREE.MathUtils.euclideanModulo(a - g.rotation.y + Math.PI, Math.PI * 2) - Math.PI
    g.rotation.y += turn * Math.min(1, dt * 11); g.position.add(d.multiplyScalar(Math.min(1, (dt * 1.25) / Math.max(dist * speed, 0.02))))
  })
  return <group ref={ref} position={world(l, l.home)}><Model name="robot" scale={0.1} />{carried && <FoodModel key={carried.id} id={carried.id} fit={0.44} shadow={false} position={[0, 0.81, 0.01]} />}</group>
}

/** Moves the camera back on narrow screens so the whole room is visible. */
function Fit({ l }) {
  const { camera, size, invalidate } = useThree()
  useEffect(() => { const k = Math.max(1, 1.66 / (size.width / size.height)); camera.position.set(0, 11.6 * k, 10.6 * k); camera.lookAt(0, 0, 0.1); invalidate() }, [camera, size.width, size.height, l, invalidate])
  return null
}

export default function Kitchen({ layout: l, run, step, speed, planned, onCell }) {
  const frame = run?.frames[step] ?? { pos: l.home, event: 'idle', path: [], known: [] }
  const known = new Set(frame.known.map(String)), boxes = run ? run.obstacles : planned
  const { dropped, taken } = useMemo(() => {
    const dropped = [], taken = new Set()
    run?.frames.slice(0, step + 1).forEach((f) => { if (f.event === 'pick') taken.add(f.target); if (f.event === 'drop') dropped.push(f.target) })
    return { dropped, taken }
  }, [run, step])
  const isl = l.furniture.find((f) => f.name === 'island'), food = (it) => ({ id: it.food_id }), busy = useMemo(() => new Set(l.furniture.flatMap((f) => Array.from({ length: f.w * f.d }, (_, i) => `${f.x + (i % f.w)},${f.y + Math.floor(i / f.w)}`))), [l])
  const pick = (e) => { if (e.delta > 4 || run) return; e.stopPropagation(); const c = [Math.floor(e.point.x + l.width / 2), Math.floor(e.point.z + l.height / 2)]; if (!busy.has(String(c))) onCell(c) }
  return (
    <>
      <Fit l={l} />
      <OrbitControls target={[0, 0, 0.1]} minDistance={5} maxDistance={60} maxPolarAngle={1.4} makeDefault /><PageScroll />
      <Model name="kitchen" />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, 0.004, 0]} onClick={pick}><planeGeometry args={[l.width, l.height]} /><meshBasicMaterial transparent opacity={0} depthWrite={false} /></mesh>
      {l.furniture.map(({ name, x, y, w, d }) => { const [wx, , wz] = world(l, [x + (w - 1) / 2, y + (d - 1) / 2]); return <Html key={name} center position={[wx, 0.1, wz + d / 2 + 0.16]} zIndexRange={[5, 0]} style={{ pointerEvents: 'none' }}><span className="hidden sm:block bg-ink text-white px-1.5 py-0.5 text-[.72rem] font-semibold whitespace-nowrap first-letter:uppercase">{NAME[name] ?? name}</span></Html> })}
      {boxes.map((c) => { const at = world(l, c), seen = known.has(String(c)); return <group key={String(c)}>{seen && <Mark at={at} color="#c42a17" opacity={0.95} open={0.06} />}<group onClick={(e) => { if (run || e.delta > 4) return; e.stopPropagation(); onCell(c) }}><Model name="carton" position={at} scale={0.1} rotation={[0, ((c[0] * 7 + c[1] * 13) % 11) * 0.05 - 0.25, 0]} /></group></group> })}
      {run?.items.filter((i) => !taken.has(i.food_id)).map((i) => { const [x, , z] = world(l, i.cell); return <FoodModel key={i.food_id} id={i.food_id} fit={0.62} position={[x, HEIGHT[i.storage] + 0.01 + i.layer * 0.5, z]} /> })}
      {dropped.map((id, k) => { const it = run.items.find((i) => i.food_id === id), [x, , z] = world(l, [isl.x + (k % 4), isl.y + (Math.floor(k / 4) % 2)]); return <FoodModel key={'d' + id} id={it.food_id} fit={0.66} position={[x, HEIGHT.island + 0.01, z]} /> })}
      {frame.path.length > 1 && <Way l={l} path={frame.path} />}
      <Sensor l={l} at={frame.pos} />
      <Robot l={l} frame={frame} speed={speed} carried={frame.carry && food(run.items.find((i) => i.food_id === frame.carry))} />
    </>
  )
}
