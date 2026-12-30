import { useEffect, useMemo, useRef } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { Html, Line, OrbitControls, useAnimations, useGLTF } from '@react-three/drei'
import * as THREE from 'three'
import FoodModel from './FoodModel'

const HEIGHT = { fridge: 1.9, stove: 0.9, counter: 0.9, pantry: 1.0, shelf: 1.0, fruit_stand: 0.7, island: 0.85, table: 0.75, basket: 0.55 }
const COLOR = { fridge: '#dfe7ea', stove: '#46535c', counter: '#e6dccb', pantry: '#b98a5a', shelf: '#a5774a', fruit_stand: '#c79a62', island: '#f0e9dc', table: '#b98a5a', basket: '#cfa66b' }
const world = (l, [x, y]) => [x - l.width / 2 + 0.5, 0, y - l.height / 2 + 0.5]

function Furniture({ l }) {
  return l.furniture.map(({ name, x, y, w, d }) => {
    const h = HEIGHT[name], [wx, , wz] = world(l, [x + (w - 1) / 2, y + (d - 1) / 2])
    return (
      <group key={name} position={[wx, 0, wz]}>
        <mesh position={[0, h / 2, 0]} castShadow receiveShadow><boxGeometry args={[w - 0.08, h, d - 0.08]} /><meshStandardMaterial color={COLOR[name]} roughness={0.7} /></mesh>
        {name !== 'fridge' && <mesh position={[0, h + 0.025, 0]} receiveShadow><boxGeometry args={[w, 0.05, d]} /><meshStandardMaterial color={name === 'stove' ? '#20292f' : '#ffffff'} roughness={0.3} /></mesh>}
        {name === 'fridge' && <><mesh position={[0, 1.25, d / 2 - 0.03]}><boxGeometry args={[w - 0.12, 0.02, 0.02]} /><meshStandardMaterial color="#8b9aa3" /></mesh><mesh position={[0.05, 1.5, d / 2]}><boxGeometry args={[0.05, 0.35, 0.05]} /><meshStandardMaterial color="#72828c" metalness={0.6} roughness={0.3} /></mesh></>}
        {name === 'stove' && [-0.45, 0.45].map((k) => <mesh key={k} position={[k, h + 0.06, 0]}><cylinderGeometry args={[0.28, 0.28, 0.02, 28]} /><meshStandardMaterial color="#c8412b" emissive="#7a1d0f" /></mesh>)}
        <Html center position={[0, h + (name === 'fridge' ? 0.55 : 0.75), 0]} zIndexRange={[5, 0]} style={{ pointerEvents: 'none' }}><span className="hidden sm:inline text-[11px] font-semibold bg-deep/75 text-white rounded px-1.5 py-0.5 whitespace-nowrap">{name.replace('_', ' ')}</span></Html>
      </group>
    )
  })
}

function RobotBody({ l, frame, next, speed, playing, carried }) {
  const { scene, animations } = useGLTF('/models/robot.glb', false)
  const ref = useRef(), { actions } = useAnimations(animations, ref)
  const target = useMemo(() => new THREE.Vector3(...world(l, frame.pos)), [frame, l])
  const moving = playing && next?.event === 'move'
  const clip = frame.event === 'done' ? 'ThumbsUp' : frame.event === 'fail' ? 'No' : moving || frame.event === 'move' && playing ? 'Walking' : 'Idle'
  useEffect(() => { scene.traverse((o) => { if (o.isMesh) o.castShadow = true }) }, [scene])
  useEffect(() => { const a = actions[clip]; if (!a) return; a.reset().fadeIn(0.2).play(); if (['ThumbsUp', 'No'].includes(clip)) { a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true } return () => { a.fadeOut(0.2) } }, [clip, actions])
  useFrame((_, dt) => {
    const g = ref.current, d = target.clone().sub(g.position), dist = d.length()
    if (dist > 2.5) { g.position.copy(target); return } // jumped by the slider
    if (dist > 0.01) {
      g.position.add(d.multiplyScalar(Math.min(1, (dt * 1.25) / Math.max(dist * speed, 0.02))))
      const a = Math.atan2(target.x - g.position.x || d.x, target.z - g.position.z || d.z), diff = THREE.MathUtils.euclideanModulo(a - g.rotation.y + Math.PI, Math.PI * 2) - Math.PI
      g.rotation.y += diff * Math.min(1, dt * 12)
    }
  })
  return <group ref={ref} position={world(l, l.home)}><primitive object={scene} scale={0.27} />{carried && <FoodModel food={{ ...carried, id: carried.food_id }} position={[0, 1.32, 0]} scale={0.42} />}</group>
}

/** Moves the camera back on narrow screens so the whole room is visible. */
function Fit({ l }) {
  const { camera, size } = useThree()
  useEffect(() => { const k = Math.max(1, 1.42 / (size.width / size.height)); camera.position.set(0, 11.2 * k, 9.6 * k); camera.lookAt(0, 0, 0.3) }, [camera, size.width, size.height, l])
  return null
}

export default function Kitchen({ layout: l, run, step, speed, playing, planned, onCell }) {
  const frame = run?.frames[step] ?? { pos: l.home, event: 'idle', path: [], known: [] }
  const known = new Set(frame.known.map(String)), obs = run ? run.obstacles : planned
  const { dropped, taken } = useMemo(() => {
    const dropped = [], taken = new Set()
    run?.frames.slice(0, step + 1).forEach((f) => { if (f.event === 'pick') taken.add(f.target); if (f.event === 'drop') dropped.push(f.target) })
    return { dropped, taken }
  }, [run, step])
  const isl = l.furniture.find((f) => f.name === 'island'), pts = frame.path.length > 1 ? frame.path.map((c) => { const [x, , z] = world(l, c); return [x, 0.06, z] }) : null
  const food = (it) => ({ id: it.food_id, model: it.model, color: it.color })
  return (
    <>
      <Fit l={l} />
      <OrbitControls target={[0, 0, 0.3]} minDistance={5} maxDistance={34} maxPolarAngle={1.4} makeDefault />
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]} receiveShadow onClick={(e) => { if (e.delta > 4 || run) return; e.stopPropagation(); onCell([Math.floor(e.point.x + l.width / 2), Math.floor(e.point.z + l.height / 2)]) }}><planeGeometry args={[l.width, l.height]} /><meshStandardMaterial color="#cddbdf" roughness={0.9} /></mesh>
      {Array.from({ length: l.width + 1 }, (_, i) => <Line key={'x' + i} points={[[i - l.width / 2, 0, -l.height / 2], [i - l.width / 2, 0, l.height / 2]]} color="#a9bcc4" lineWidth={1} />)}
      {Array.from({ length: l.height + 1 }, (_, i) => <Line key={'y' + i} points={[[-l.width / 2, 0, i - l.height / 2], [l.width / 2, 0, i - l.height / 2]]} color="#a9bcc4" lineWidth={1} />)}
      <mesh position={[0, 1.1, -l.height / 2 - 0.08]} receiveShadow><boxGeometry args={[l.width, 2.3, 0.12]} /><meshStandardMaterial color="#5f8ea3" /></mesh>
      <Furniture l={l} />
      {obs.map((c) => { const seen = known.has(String(c)); return <mesh key={String(c)} position={[world(l, c)[0], 0.3, world(l, c)[2]]} castShadow onClick={(e) => { if (run) return; e.stopPropagation(); onCell(c) }}><boxGeometry args={[0.72, 0.6, 0.72]} /><meshStandardMaterial color={seen ? '#d1451f' : '#7c8f99'} transparent={!seen} opacity={seen ? 1 : 0.55} /></mesh> })}
      {run?.items.filter((i) => !taken.has(i.food_id)).map((i) => { const [x, , z] = world(l, i.cell); const h = HEIGHT[i.storage] + 0.05 + i.layer * 0.5; return <FoodModel key={i.food_id} food={food(i)} position={[x, h, z]} scale={0.62} /> })}
      {dropped.map((id, k) => { const it = run.items.find((i) => i.food_id === id), [x, , z] = world(l, [isl.x + (k % 4), isl.y + Math.floor(k / 4) % 2]); return <FoodModel key={'d' + id} food={food(it)} position={[x, 0.9, z]} scale={0.6} /> })}
      {pts && <Line points={pts} color="#e59a1b" lineWidth={5} />}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[world(l, frame.pos)[0], 0.02, world(l, frame.pos)[2]]}><planeGeometry args={[l.sensor_range * 2 + 1, l.sensor_range * 2 + 1]} /><meshBasicMaterial color="#0b7a5e" transparent opacity={0.13} depthWrite={false} /></mesh>
      <RobotBody l={l} frame={frame} next={run?.frames[step + 1]} speed={speed} playing={playing} carried={frame.carry && run.items.find((i) => i.food_id === frame.carry)} />
    </>
  )
}
