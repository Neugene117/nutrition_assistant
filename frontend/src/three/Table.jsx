import { Suspense, useEffect, useMemo, useRef, useState } from 'react'
import { createPortal, useFrame, useThree } from '@react-three/fiber'
import * as THREE from 'three'
import FoodModel from './FoodModel'
import { calm, graphics, keepMoving, Studio } from './Stage'

const TILT = 0.27, FAR = 9, FOV = 24, MOUTH = new THREE.Vector3(0, 1.478, 0.12), v = new THREE.Vector3()
const ease = (t) => t * t * (3 - 2 * t)

const plaster = () => new THREE.ShaderMaterial({
  vertexShader: 'varying vec3 n, p; void main() { n = mat3(modelMatrix) * normal; p = position; gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
  fragmentShader: `varying vec3 n, p; void main() { vec3 N = normalize(n); float k = max(dot(N, normalize(vec3(-.5, .68, .54))), 0.), r = max(dot(N, normalize(vec3(.9, .1, .2))), 0.);
    vec3 c = vec3(.60, .69, .74) + vec3(.44, .36, .31) * k + vec3(.02, .05, .07) * r; c *= 1. - .16 * smoothstep(0., -2.2, p.y); gl_FragColor = vec4(min(c, vec3(1.)), 1.); }`,
})

/** One food that falls onto the table, turns there slowly, and is eaten when the explanation starts. */
function Served({ id, gone, eaten, spot, bump }) {
  const ref = useRef(), s = useRef({ y: calm() ? 0 : 2.7, v: 0, out: 0, eat: 0, tilt: 0.16, rest: calm() }).current, { camera } = useThree((x) => x.previousRoot?.getState() ?? x)
  useFrame((_, dt) => {
    dt = Math.min(dt, 0.05); const g = ref.current, f = spot.current; if (!g) return
    if (!s.rest) {
      s.v -= 21 * dt; s.y += s.v * dt; s.tilt *= Math.exp(-4.5 * dt); keepMoving()
      if (s.y < 0) { s.y = 0; bump.current += s.v * 0.011; if (Math.abs(s.v) < 0.9) { s.rest = true; s.v = 0 } else s.v *= -0.27 }
    }
    if (gone) { s.out = Math.min(1, s.out + dt * 2.9); keepMoving() }
    const aim = eaten ? 1 : 0; if (s.eat !== aim) { s.eat = THREE.MathUtils.clamp(s.eat + Math.sign(aim - s.eat) * dt * (eaten ? 0.82 : 3), 0, 1); keepMoving(); if (!eaten && s.eat < 0.5) { s.eat = 0; s.y = 2.7; s.v = 0; s.rest = calm() } }
    const e = ease(s.eat), o = s.out * s.out; g.visible = e < 0.985 && s.out < 1
    v.copy(MOUTH).project(camera); const mx = v.x * f.w, my = v.y * f.h
    g.position.set(f.x + (mx - f.x) * e - o * 2.4, f.y * (1 - e) + my * e + Math.sin(e * Math.PI) * 0.5 + s.y + Math.sin(o * Math.PI) * 0.15, 0)
    g.scale.setScalar(f.size * (1 - 0.94 * e ** 1.7)); g.rotation.set(0, 0, s.tilt * (1 - e)); g.children[0].rotation.y += dt * (0.22 + e * 3)
  })
  return <group ref={ref}><group rotation={[0, 0, 0]}><FoodModel id={id} fit={1} shadow /></group></group>
}

/**
 * A round white table in front of the picture. It has its own camera, so the food stays near while the big camera travels through the body.
 * food: id of the food that is served, eaten: it is on its way through the body, lift: height of the card below; the table rises above it.
 */
export default function Table({ food, eaten, lift }) {
  const back = useThree((s) => s.scene), size = useThree((s) => s.size), [list, setList] = useState([]), soft = graphics() !== 'gpu'
  const front = useMemo(() => { const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(FOV, 1, 0.1, 40); camera.position.set(0, Math.sin(TILT) * FAR, Math.cos(TILT) * FAR); camera.lookAt(0, 0, 0); return { scene, camera } }, [])
  const spot = useRef({ x: 0, y: 0, w: 1, h: 1, size: 1, low: 0, up: 0 }), bump = useRef(0), dip = useRef({ y: 0, v: 0 }).current, top = useRef(), low = useRef(food ? 0 : 1)
  useEffect(() => { back.userData.front = front; return () => { delete back.userData.front } }, [back, front])
  useEffect(() => {
    const a = size.width / size.height, c = front.camera; c.aspect = a; c.updateProjectionMatrix(); const h = Math.tan((FOV * Math.PI) / 360) * FAR, w = h * a, k = Math.min(1.1, Math.max(0.7, w / 1.62))
    Object.assign(spot.current, { w, h, size: 0.98 * k, x: -w + 0.8 * k, low: -h + 0.5 * k }); keepMoving(300)
  }, [size, front])
  useEffect(() => { setList((l) => [...l.filter((x) => !x.gone).map((x) => ({ ...x, gone: x.id !== food })), ...(food && !l.some((x) => x.id === food && !x.gone) ? [{ id: food, key: `${food}${Date.now()}`, gone: false }] : [])]); const t = setTimeout(() => setList((l) => l.filter((x) => !x.gone)), 700); return () => clearTimeout(t) }, [food])
  const geo = useMemo(() => new THREE.LatheGeometry([[0, 0], [0.63, 0], [0.672, -0.007], [0.7, -0.028], [0.708, -0.06], [0.708, -3]].map((p) => new THREE.Vector2(...p)), 72), []), mat = useMemo(plaster, [])
  useEffect(() => () => { geo.dispose(); mat.dispose() }, [geo, mat])
  useFrame((_, dt) => {
    dt = Math.min(dt, 0.05); dip.v += bump.current * 9; bump.current = 0; dip.v += (-190 * dip.y - 15 * dip.v) * dt; dip.y += dip.v * dt
    const aim = food && !eaten ? 0 : 1, d = aim - low.current; if (Math.abs(d) > 0.002) { low.current += d * (1 - Math.exp(-4.2 * dt)); keepMoving() }
    if (Math.abs(dip.y) + Math.abs(dip.v) > 0.002) keepMoving()
    const f = spot.current, want = ((lift?.current ?? 0) / size.height) * 2 * f.h; if (Math.abs(want - f.up) > 0.002) { f.up += (want - f.up) * (1 - Math.exp(-3.2 * dt)); keepMoving() } f.y = f.low + f.up
    top.current.position.set(f.x, f.y * (1 - low.current) - (f.h + 1) * low.current + dip.y, 0); top.current.scale.setScalar(f.size); front.scene.visible = low.current < 0.995 || list.length > 0
  })
  return createPortal(<>
    <mesh ref={top} geometry={geo} material={mat} />
    {list.map((x) => <Suspense key={x.key} fallback={null}>{!soft && <Studio lamp={1.5} />}<Served id={x.id} gone={x.gone} eaten={eaten} spot={spot} bump={bump} /></Suspense>)}
  </>, front.scene, { camera: front.camera })
}
