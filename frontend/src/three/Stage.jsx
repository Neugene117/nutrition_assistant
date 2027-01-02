import { Component, Suspense, useEffect, useLayoutEffect, useMemo, useRef } from 'react'
import { Canvas, useFrame, useThree } from '@react-three/fiber'
import { useEnvironment, useProgress } from '@react-three/drei'
import * as THREE from 'three'
import { Writing } from '../components/motion'

/** Checks once what this computer can draw: 'none', 'software' (no suitable graphics chip, the processor draws) or 'gpu'. Three.js needs WebGL 2. */
let found
export function graphics() {
  if (found) return found
  if (import.meta.env.DEV) { const q = new URLSearchParams(location.search).get('graphics'); if (q) return (found = q) }
  try {
    const gl = document.createElement('canvas').getContext('webgl2')
    if (!gl) return (found = 'none')
    const info = gl.getExtension('WEBGL_debug_renderer_info')
    const name = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER))
    gl.getExtension('WEBGL_lose_context')?.loseContext()
    return (found = /swiftshader|basic render|llvmpipe|softpipe|software/i.test(name) ? 'software' : 'gpu')
  } catch { return (found = 'none') }
}
const moving = { until: 0 }
/** Called while something in a resting scene still changes, for example while a model appears. */
export const keepMoving = (ms = 150) => { moving.until = Math.max(moving.until, performance.now() + ms) }
export const calm = () => matchMedia('(prefers-reduced-motion: reduce)').matches
const REST = 45000 // after this time without anybody at the computer a moving scene pauses too

/**
 * Draws only when there is something new to see. A processor that has to draw 3D by itself also gets time for clicks and typing between two pictures,
 * a size that it can draw smoothly while things move, and one very sharp picture as soon as they stop.
 * A scene may carry a second layer in front (scene.userData.front): the table with the food stands closer to the viewer than the body.
 */
function Pace({ still, awake, soft, dpr }) {
  const { gl, scene, camera, invalidate, setDpr, size } = useThree(), px = useMemo(() => new Uint8Array(4), []), s = useRef({ cost: 0, low: 0.8, sharp: false, n: 0, seen: 0, rests: false, drawn: false, t: 0, last: 0, gap: 0, fine: 0 }).current
  const live = useRef(); live.current = { still, awake, scene, camera, best: Math.min(2, Math.max(1, Math.sqrt(1.3e6 / (size.width * size.height || 1)))) }
  const draw = () => {
    const { scene, camera } = live.current, f = scene.userData.front; gl.render(scene, camera); s.drawn = true
    if (f?.scene.visible) { gl.autoClear = false; gl.clearDepth(); gl.render(f.scene, f.camera); gl.autoClear = true }
  }
  // a canvas that gets another size is empty: it is filled again at once, otherwise it would flicker
  const sharpness = (d) => { dpr.current = d; setDpr(d); draw() }
  useLayoutEffect(() => { if (s.drawn && size.width) draw() }, [size.width, size.height]) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => {
    const wake = () => { s.seen = performance.now(); if (s.rests) { s.rests = false; invalidate() } }, on = ['pointermove', 'pointerdown', 'keydown', 'wheel', 'touchstart', 'focus']
    wake(); on.forEach((e) => window.addEventListener(e, wake, { passive: true })); return () => { on.forEach((e) => window.removeEventListener(e, wake)); clearTimeout(s.t) }
  }, [s, invalidate])
  useEffect(() => { s.seen = performance.now(); s.rests = false; invalidate() }, [still, awake, s, invalidate])
  useFrame(() => {
    const start = performance.now(), { still, awake, best } = live.current; clearTimeout(s.t); draw()
    const go = start < moving.until || (!still && (awake || start - s.seen < REST)); s.rests = !go && !still
    if (!soft) { // a weak graphics chip gets fewer points while things move, and every point again as soon as they rest
      const full = Math.min(2, Math.max(1, devicePixelRatio || 1)), gap = start - s.last; s.last = go ? start : 0; if (!s.fine) s.fine = full
      if (!go) { if (s.fine < full && !s.sharp) { s.sharp = true; sharpness(full) } return }
      if (s.sharp) { s.sharp = false; sharpness(s.fine) } else if (gap < 600) { s.gap = s.gap ? s.gap * 0.93 + gap * 0.07 : gap; if (++s.n > 45) { s.n = 0; if (s.gap > 29 && s.fine > 0.8) { s.fine = Math.max(0.75, s.fine * 0.8); s.gap = 0; sharpness(s.fine) } } }
      invalidate(); return
    }
    const c = gl.getContext(); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, px) // waits until the picture is finished
    const ms = performance.now() - start; if (import.meta.env.DEV) window.__frame = Math.max(1, Math.round(ms))
    if (s.sharp) { if (go || ms > 60) { s.sharp = false; sharpness(s.low) } } else {
      s.cost = s.cost ? s.cost * 0.8 + ms * 0.2 : ms
      if (++s.n % 10 === 0) { const d = Math.min(1, Math.max(0.6, s.low * (s.cost > 140 ? 0.85 : s.cost < 70 ? 1.12 : 1))); if (Math.abs(d - s.low) > 0.03) sharpness((s.low = d)) }
    }
    s.t = setTimeout(() => { if (go) invalidate(); else if (!s.sharp) { s.sharp = true; sharpness(best) } }, go ? Math.max(16, s.cost * 0.6) : 240)
  }, 1)
  return null
}

/** The light of a photo studio: a real studio as the surroundings, and one large soft lamp from the upper left. Computers without a graphics chip use the light that is stored in the models. */
export function Studio({ into, lamp = 1.5, shadows = false, span = 9 }) {
  const env = useEnvironment({ files: '/studio.hdr' }), scene = useThree((s) => s.scene), invalidate = useThree((s) => s.invalidate), to = into ?? scene
  useEffect(() => { to.environment = env; to.environmentIntensity = 0.88; to.environmentRotation = new THREE.Euler(0, 2.3, 0); keepMoving(400); invalidate(); return () => { to.environment = null } }, [env, to, invalidate])
  return <><directionalLight position={[-3.4, 6, 3.4]} intensity={lamp} color="#fffaf2" castShadow={shadows} shadow-mapSize={[2048, 2048]} shadow-radius={9} shadow-blurSamples={18} shadow-bias={-0.0004} shadow-normalBias={0.02}><orthographicCamera attach="shadow-camera" args={[-span, span, span, -span, 0.1, 30]} /></directionalLight><directionalLight position={[4, 2.4, -3]} intensity={lamp * 0.3} color="#dcefff" /></>
}

/** On a phone: a finger that moves up or down over the picture scrolls the page, sideways it turns the model. Belongs behind the OrbitControls. */
export function PageScroll() { const gl = useThree((s) => s.gl); useEffect(() => { gl.domElement.style.touchAction = 'pan-y' }); return null }

class Guard extends Component {
  state = { bad: false }
  static getDerivedStateFromError() { return { bad: true } }
  render() { return this.state.bad ? <NoGL text="The 3D view could not be loaded. The information beside it still works." /> : this.props.children }
}
const NoGL = ({ text }) => <div className="absolute inset-0 grid place-items-center p-8 text-center text-soft">{text}</div>
function Progress() { const { active } = useProgress(); return active ? <div className="absolute inset-0 grid place-items-center pointer-events-none"><Writing label="Loading 3D…" /></div> : null }

/** Shared 3D canvas with a transparent background. studio: real lamps and reflections for foods. still: nothing moves by itself. awake: never pauses. */
export default function Stage({ children, camera, label, shadows = false, studio = false, still = false, awake = false, wait = true, lamp, span, ...rest }) {
  const g = graphics(), soft = g === 'software', dpr = useRef(soft ? 0.8 : [1, 2])
  if (g === 'none') return <NoGL text="This browser has 3D graphics (WebGL 2) turned off. All text and tables still work." />
  return (
    <Guard>
      <Canvas dpr={dpr.current} camera={camera} shadows={shadows && !soft ? { type: THREE.VSMShadowMap } : false} frameloop="demand" aria-label={label} role="img" gl={{ antialias: !soft, powerPreference: 'high-performance', preserveDrawingBuffer: import.meta.env.DEV, toneMapping: THREE.NeutralToneMapping }} {...rest}>
        <Pace still={still} awake={awake} soft={soft} dpr={dpr} />
        <Suspense fallback={null}>{studio && !soft && <Studio shadows={shadows} lamp={lamp} span={span} />}{children}</Suspense>
      </Canvas>
      {wait && <Progress />}
    </Guard>
  )
}
