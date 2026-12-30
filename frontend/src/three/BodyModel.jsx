import { useEffect, useMemo, useRef } from 'react'
import { CameraControls, useGLTF } from '@react-three/drei'
import * as THREE from 'three'

const PARTS = ['skin', 'bones', 'muscles', 'brain', 'eyes', 'heart', 'blood', 'lungs', 'liver', 'stomach', 'gut', 'kidneys']
const COLOR = { skin: '#c98f6b', bones: '#eee4cd', muscles: '#b2403c', brain: '#e79ba6', eyes: '#f4f8fb', heart: '#d4342f', blood: '#e0262d', lungs: '#ea9d95', liver: '#8e4130', stomach: '#e39a70', gut: '#dc917f', kidneys: '#a5463b' }
export const LAYERS = { organs: 'Organs', muscles: 'Muscles', bones: 'Skeleton', skin: 'Skin' }
// what is solid, faint or hidden in each layer: 1 solid, 0.x see-through, 0 hidden
const VIEW = {
  organs: (p) => (p === 'skin' ? 0.13 : p === 'muscles' ? 0 : p === 'bones' ? 0.16 : 1),
  muscles: (p) => (p === 'skin' ? 0 : p === 'muscles' ? 1 : p === 'eyes' || p === 'bones' ? 1 : 0),
  bones: (p) => (p === 'skin' ? 0.1 : p === 'bones' ? 1 : 0),
  skin: (p) => (p === 'skin' ? 0.55 : p === 'eyes' || p === 'bones' ? 1 : 0),
}
const url = (p) => `/models/body/${p}.glb`
useGLTF.preload(PARTS.map(url), false)

function Part({ id, layer, selected, onSelect }) {
  const { scene } = useGLTF(url(id), false)
  const geometry = useMemo(() => { let g; scene.traverse((o) => { if (o.isMesh) g = o.geometry }); return g }, [scene])
  const base = VIEW[layer](id), on = selected === id
  const dim = selected && !on && !(selected === layer)
  const opacity = on ? 1 : dim ? (base === 1 ? 0.16 : id === 'skin' ? 0.05 : 0.08) : base
  if (!opacity) return null
  const solid = opacity === 1
  return (
    <mesh geometry={geometry} renderOrder={solid ? 0 : id === 'skin' ? 3 : 2} raycast={base >= 0.5 || on ? THREE.Mesh.prototype.raycast : () => null}
      onClick={(e) => { if (e.delta < 5) { e.stopPropagation(); onSelect(id) } }}>
      <meshStandardMaterial key={String(solid)} color={COLOR[id]} roughness={id === 'eyes' ? 0.2 : 0.55} transparent={!solid} opacity={opacity} depthWrite={solid} emissive={on ? COLOR[id] : '#000'} emissiveIntensity={on ? 0.35 : 0} />
    </mesh>
  )
}

export default function BodyModel({ layer, selected, onSelect }) {
  const cam = useRef(), boxes = useRef({})
  const all = useGLTF(PARTS.map(url), false)
  useMemo(() => PARTS.forEach((p, i) => { boxes.current[p] = new THREE.Box3().setFromObject(all[i].scene) }), [all])
  useEffect(() => {
    const c = cam.current; if (!c) return
    const whole = !selected || ['skin', 'bones', 'muscles', 'blood'].includes(selected)
    const b = boxes.current[whole ? 'skin' : selected], s = b.getBoundingSphere(new THREE.Sphere())
    const r = whole ? 0.93 : Math.max(s.radius * 1.9, 0.16)
    c.setTarget(s.center.x, s.center.y, s.center.z, true)
    const aspect = c.camera.aspect, d = r / Math.sin((c.camera.fov * Math.PI) / 360) / Math.min(1, aspect * (whole ? 1.7 : 1))
    c.dollyTo(d, true)
  }, [selected, layer])
  return (
    <>
      {PARTS.map((p) => <Part key={p} id={p} layer={layer} selected={selected} onSelect={onSelect} />)}
      <CameraControls ref={cam} makeDefault minDistance={0.3} maxDistance={4.5} smoothTime={0.35} />
    </>
  )
}
