import { Suspense, useEffect, useRef, useState } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { OrbitControls } from '@react-three/drei'
import FoodModel from './FoodModel'
import { calm, graphics, keepMoving, PageScroll } from './Stage'

const R = 2.9, STEP = 1.9, curve = (t) => 1 - (1 - t) ** 3.4 * Math.cos(t * 2.2)

/** One place on the big turning plate. It moves only after its model is ready, so that nothing appears out of thin air. */
function Place({ id, dir, gone, onReady, fit }) {
  const ref = useRef(), s = useRef({ t: dir && !calm() ? 0 : 1, out: 0 }).current
  useEffect(() => { onReady?.(); keepMoving(300) }, []) // eslint-disable-line react-hooks/exhaustive-deps
  useFrame((_, dt) => {
    dt = Math.min(dt, 0.05); const g = ref.current; if (!g) return
    if (s.t < 1) { s.t = Math.min(1, s.t + dt / 1.05); keepMoving() }
    if (gone && s.out < 1) { s.out = Math.min(1, s.out + dt / 0.72); keepMoving() }
    const a = (1 - curve(s.t)) * STEP * dir - s.out * s.out * STEP * gone, turn = a * 1.1
    g.position.set(Math.sin(a) * R, 0, Math.cos(a) * R - R); g.rotation.y = turn; g.visible = s.out < 1
  })
  return <group ref={ref}><Turn><FoodModel id={id} fit={fit} /></Turn></group>
}
function Turn({ children }) { const r = useRef(); useFrame((_, dt) => { if (!calm() && graphics() === 'gpu') r.current.rotation.y += Math.min(dt, 0.05) * 0.16 }); return <group ref={r}>{children}</group> }

/** Foods on a turning plate: the next one comes round from the side while the old one leaves. */
export default function Turntable({ id, order, fit = 1.55, height = 0.56 }) {
  const [list, set] = useState([{ id, key: id, dir: 0, gone: 0 }]), now = useRef(id), { invalidate } = useThree()
  useEffect(() => {
    if (id === now.current) return
    const a = order.indexOf(now.current), b = order.indexOf(id), dir = b >= a ? 1 : -1; now.current = id
    set((l) => [...l.filter((x) => !x.gone && !x.wait), { id, key: `${id}-${Date.now()}`, dir, gone: 0, wait: true }]); invalidate()
  }, [id, order, invalidate])
  const ready = (key) => { set((l) => l.map((x) => (x.key === key ? { ...x, wait: false } : { ...x, gone: l.find((y) => y.key === key)?.dir || 1 }))); setTimeout(() => { set((l) => l.filter((x) => !x.gone)); invalidate() }, 900) }
  return (
    <>
      {list.map((x) => <Suspense key={x.key} fallback={null}><Place id={x.id} dir={x.dir} gone={x.gone} fit={fit} onReady={x.dir ? () => ready(x.key) : undefined} /></Suspense>)}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.002, 0]} receiveShadow renderOrder={-3}><planeGeometry args={[14, 14]} /><shadowMaterial color="#17333f" opacity={0.3} /></mesh>
      <OrbitControls target={[0, height, 0]} minDistance={2} maxDistance={6} minPolarAngle={0.3} maxPolarAngle={1.5} enablePan={false} enableZoom enableDamping dampingFactor={0.07} makeDefault /><PageScroll />
    </>
  )
}
