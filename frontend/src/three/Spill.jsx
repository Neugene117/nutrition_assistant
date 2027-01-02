import { useEffect, useMemo, useRef, useState } from 'react'
import { useFrame, useThree } from '@react-three/fiber'
import { useGLTF } from '@react-three/drei'
import * as CANNON from 'cannon-es'
import * as THREE from 'three'
import { dress } from './FoodModel'
import Stage, { calm, graphics, keepMoving } from './Stage'

const URL = '/models/hero.glb'
// the order in which the foods fall
const FALL = ['banana', 'eggplant', 'broccoli', 'corn', 'pepper', 'mango', 'carrot', 'tomato', 'orange', 'avocado', 'apple', 'lemon', 'pear', 'onion', 'green', 'half', 'strawberry', 'tomato2', 'lime', 'strawberry2', 'carrot2', 'banana', 'egg', 'potato', 'broccoli', 'pepper', 'strawberry', 'tomato', 'lemon', 'half', 'apple', 'orange', 'strawberry2', 'lime', 'mango', 'tomato2', 'pear', 'strawberry', 'carrot', 'lemon']
const EL = 0.78, FOV = 27, TAN = Math.tan((FOV * Math.PI) / 360)

/** Real foods that fall onto the paper, roll and come to rest below the headline. They can be pushed, picked up and thrown. */
function Foods({ few, far, line }) {
  const { nodes } = useGLTF(URL, false), { camera, gl, size, invalidate } = useThree(), refs = useRef([]), held = useRef(null)
  const names = useMemo(() => FALL.filter((n) => nodes[n]).slice(0, few ? 19 : 40), [nodes, few])
  useMemo(() => Object.values(nodes).forEach((n) => dress(n)), [nodes])
  // the part of the floor that can be seen below the headline. v is a height in the picture: 0 is the top edge, 1 the bottom edge
  const room = useMemo(() => {
    const floor = (v) => { const t = (v * 2 - 1) * TAN; return (t * far) / (Math.sin(EL) + t * Math.cos(EL)) }
    const front = floor(1.04), back = Math.min(front - 2.5, floor(line + 0.03)), x = TAN * (size.width / size.height) * (far - ((front + back) / 2) * Math.cos(EL)) * 0.98; return { x, back, front }
  }, [size, far, line])
  const sim = useMemo(() => {
    const world = new CANNON.World({ gravity: new CANNON.Vec3(0, -34, 0), allowSleep: true }); world.broadphase = new CANNON.SAPBroadphase(world); world.solver.iterations = 8; world.solver.tolerance = 0.002
    const food = new CANNON.Material('food'), ground = new CANNON.Material('ground'); world.addContactMaterial(new CANNON.ContactMaterial(food, ground, { friction: 0.5, restitution: 0.26 })); world.addContactMaterial(new CANNON.ContactMaterial(food, food, { friction: 0.32, restitution: 0.2 }))
    const wall = (p, e) => { const b = new CANNON.Body({ type: CANNON.Body.STATIC, material: ground, shape: new CANNON.Plane() }); b.position.set(...p); b.quaternion.setFromEuler(...e); world.addBody(b); return b }
    wall([0, 0, 0], [-Math.PI / 2, 0, 0]); const walls = [wall([-9, 0, 0], [0, Math.PI / 2, 0]), wall([9, 0, 0], [0, -Math.PI / 2, 0]), wall([0, 0, -5], [0, 0, 0]), wall([0, 0, 5], [0, Math.PI, 0])]
    const rnd = (i, k) => { const x = Math.sin(i * 91.7 + k * 47.3) * 43758.5; return x - Math.floor(x) }
    const bodies = names.map((n, i) => {
      const balls = nodes[n].userData.balls, b = new CANNON.Body({ mass: 1, material: food, sleepSpeedLimit: 0.35, sleepTimeLimit: 0.3 }); let m = 0
      for (let k = 0; k < balls.length; k += 4) { const r = balls[k + 3]; b.addShape(new CANNON.Sphere(r), new CANNON.Vec3(balls[k], balls[k + 1], balls[k + 2])); m += r ** 3 }
      b.mass = Math.max(0.15, m * 4); b.updateMassProperties(); b.at = 0.15 + i * 0.07; b.rnd = [rnd(i, 1), rnd(i, 2), rnd(i, 3), rnd(i, 4)]; return b
    })
    const hand = new CANNON.Body({ type: CANNON.Body.KINEMATIC, shape: new CANNON.Sphere(0.5), position: new CANNON.Vec3(0, -9, 0) }); world.addBody(hand)
    const hook = new CANNON.Body({ type: CANNON.Body.STATIC, collisionFilterGroup: 0, collisionFilterMask: 0 }); hook.addShape(new CANNON.Sphere(0.1)); world.addBody(hook)
    return { world, walls, bodies, hand, hook, t: 0, left: 0 }
  }, [names, nodes])
  useEffect(() => { const w = sim.walls; w[0].position.x = -room.x; w[1].position.x = room.x; w[2].position.z = room.back; w[3].position.z = room.front; sim.bodies.forEach((b) => b.wakeUp()); keepMoving(500); invalidate() }, [room, sim, invalidate])

  useEffect(() => {
    const el = gl.domElement, ray = new THREE.Raycaster(), p = new THREE.Vector2(), hit = new THREE.Vector3(), flat = new THREE.Plane(new THREE.Vector3(0, 1, 0), 0); let still
    const aim = (e, y) => { const r = el.getBoundingClientRect(); p.set(((e.clientX - r.left) / r.width) * 2 - 1, -((e.clientY - r.top) / r.height) * 2 + 1); ray.setFromCamera(p, camera); flat.constant = -y; return ray.ray.intersectPlane(flat, hit) }
    const move = (e) => {
      const h = held.current; if (h) { if (aim(e, h.y)) { sim.hook.position.set(Math.max(-room.x, Math.min(room.x, hit.x)), h.y, Math.max(room.back, Math.min(room.front, hit.z))); h.body.wakeUp() } invalidate(); return }
      if (e.pointerType === 'touch' || !aim(e, 0.45)) return
      const d = sim.hand, now = performance.now(), dt = Math.min(0.05, Math.max(0.008, (now - (d.seen ?? 0)) / 1000)), far = now - (d.seen ?? 0) > 120; d.seen = now
      if (far) { d.position.set(hit.x, 0.45, hit.z); d.velocity.set(0, 0, 0) } else { const vx = (hit.x - d.position.x) / dt, vz = (hit.z - d.position.z) / dt, k = Math.min(1, 9 / Math.hypot(vx, vz)); d.velocity.set(vx * k, 0, vz * k); sim.bodies.forEach((b) => b.position.distanceTo(d.position) < 2.4 && b.wakeUp()) }
      clearTimeout(still); still = setTimeout(() => { d.velocity.set(0, 0, 0); d.position.y = -9 }, 90); const over = find(); el.style.cursor = over ? 'grab' : ''; invalidate()
    }
    const find = () => { const q = ray.intersectObjects(refs.current.filter(Boolean), true).find((x) => x.object.material.name !== 'shadow'); if (!q) return null; let o = q.object; while (o && o.userData.i == null) o = o.parent; return o ? { body: sim.bodies[o.userData.i], point: q.point } : null }
    const down = (e) => { aim(e, 0); const f = find(); if (!f) return; const b = f.body, local = b.pointToLocalFrame(new CANNON.Vec3(f.point.x, f.point.y, f.point.z)), y = Math.max(1.5, f.point.y + 0.9); sim.hand.position.y = -9; sim.hook.position.set(f.point.x, y, f.point.z); const c = new CANNON.PointToPointConstraint(b, local, sim.hook, new CANNON.Vec3(), 60 * b.mass); sim.world.addConstraint(c); b.wakeUp(); held.current = { body: b, c, y }; el.setPointerCapture?.(e.pointerId); el.style.cursor = 'grabbing'; e.preventDefault(); invalidate() }
    const up = () => { const h = held.current; if (!h) return; sim.world.removeConstraint(h.c); held.current = null; el.style.cursor = '' }
    el.addEventListener('pointermove', move); el.addEventListener('pointerdown', down); window.addEventListener('pointerup', up); window.addEventListener('pointercancel', up)
    return () => { el.removeEventListener('pointermove', move); el.removeEventListener('pointerdown', down); window.removeEventListener('pointerup', up); window.removeEventListener('pointercancel', up); clearTimeout(still) }
  }, [gl, camera, sim, room, invalidate])

  const advance = (dt) => {
    sim.t += dt
    sim.bodies.forEach((b, i) => { if (!b.world && sim.t > b.at) { const [a, c, d, e] = b.rnd, side = (i * 0.618034 + 0.31) % 1; b.position.set((side * 2 - 1) * room.x * 0.84, 7.5 + d * 2, room.back + (room.front - room.back) * (0.3 + c * 0.45)); b.quaternion.setFromEuler(a * 6, c * 6, e * 6); b.velocity.set((e - 0.5) * 3, -7, (a - 0.5) * 2); b.angularVelocity.set((c - 0.5) * 9, (a - 0.5) * 9, (d - 0.5) * 9); sim.world.addBody(b) } })
    // a real fruit that rolls slowly is stopped by its weight on the paper, so slow foods lose speed faster
    sim.bodies.forEach((b) => { const slow = b.velocity.length() + b.angularVelocity.length() * 0.4 < 1.3, hung = held.current?.body === b; b.angularDamping = hung ? 0.9 : slow ? 0.93 : 0.45; b.linearDamping = hung ? 0.5 : slow ? 0.7 : 0.12 })
    sim.world.step(1 / 90, dt, 6)
  }
  useFrame((_, dt) => {
    let busy = !!held.current
    if (import.meta.env.DEV && location.search.includes('skip') && !sim.skipped) { sim.skipped = true; for (let i = 0; i < 260; i++) advance(1 / 24) }
    advance(Math.min(dt, 1 / 24))
    sim.bodies.forEach((b, i) => { const g = refs.current[i]; if (!g) return; g.visible = !!b.world; if (!b.world || b.sleepState !== CANNON.Body.SLEEPING) busy = true; g.position.copy(b.position); g.quaternion.copy(b.quaternion) })
    if (busy) keepMoving()
  })
  return names.map((n, i) => <group key={i} ref={(g) => { refs.current[i] = g }} userData={{ i }} visible={false}><One of={nodes[n]} /></group>)
}
function One({ of }) { const c = useMemo(() => of.clone(), [of]); return <primitive object={c} /> }

function View({ far }) {
  const { camera, size } = useThree()
  useEffect(() => { camera.position.set(0, Math.sin(EL) * far, Math.cos(EL) * far); camera.fov = FOV; camera.lookAt(0, 0, 0); camera.updateProjectionMatrix() }, [camera, size, far])
  return null
}

/** The opening picture, in front of the headline (under). Without a graphics chip, or if animations are turned off, it is a photograph of the same foods. */
export default function Spill({ under }) {
  const box = useRef(), [few] = useState(() => Math.min(innerWidth, innerHeight) < 560), far = few ? 12.4 : 14, [line, setLine] = useState(0)
  const live = graphics() === 'gpu' && !calm()
  useEffect(() => {
    if (!live) return
    const look = () => { const a = box.current?.getBoundingClientRect(), b = under.current?.getBoundingClientRect(); if (a?.height && b?.height) setLine(Math.round(((b.bottom - a.top) / a.height) * 50) / 50) }
    look(); const o = new ResizeObserver(look); o.observe(box.current); o.observe(under.current); return () => o.disconnect()
  }, [live, under])
  if (!live) return <img src="/hero.webp" alt="" draggable={false} className="drop absolute left-1/2 -translate-x-1/2 bottom-[-7.5%] w-[max(132%,43rem)] max-w-none" />
  return (
    <div ref={box} className="absolute inset-0">
      <Stage studio shadows still span={9} lamp={1.7} wait={false} camera={{ position: [0, 10, 10], fov: FOV }} label="Fresh foods that fall onto a sheet of blue paper. You can push them and pick them up.">
        <View far={far} />{line > 0 && <Foods few={few} far={far} line={line} />}
        <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow renderOrder={-2}><planeGeometry args={[60, 60]} /><shadowMaterial color="#17333f" opacity={0.42} /></mesh>
      </Stage>
    </div>
  )
}
