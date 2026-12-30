import { Component, Suspense, useEffect, useMemo, useRef } from 'react'
import { addAfterEffect, addEffect, Canvas, useThree } from '@react-three/fiber'
import { useProgress } from '@react-three/drei'

/** Checks once what this computer can draw: 'none', 'software' (no suitable graphics chip, the processor draws) or 'gpu'. Three.js needs WebGL 2. */
let found
export function graphics() {
  if (found) return found
  try {
    const gl = document.createElement('canvas').getContext('webgl2')
    if (!gl) return (found = 'none')
    const info = gl.getExtension('WEBGL_debug_renderer_info')
    const name = String(gl.getParameter(info ? info.UNMASKED_RENDERER_WEBGL : gl.RENDERER))
    gl.getExtension('WEBGL_lose_context')?.loseContext()
    return (found = /swiftshader|basic render|llvmpipe|softpipe|software/i.test(name) ? 'software' : 'gpu')
  } catch { return (found = 'none') }
}
/** For a processor that draws 3D itself: waits for each picture, leaves time for clicks and typing, and picks the sharpest picture it can draw smoothly. */
function Pace({ calm }) {
  const rest = useRef(calm); rest.current = calm
  const { gl, invalidate, setDpr } = useThree(), cost = useRef(0), dpr = useRef(0.75), n = useRef(0), px = useMemo(() => new Uint8Array(4), [])
  useEffect(() => {
    let t, start = 0
    const before = addEffect(() => { start = performance.now() })
    const after = addAfterEffect(() => {
      const c = gl.getContext(); c.readPixels(0, 0, 1, 1, c.RGBA, c.UNSIGNED_BYTE, px)
      const ms = performance.now() - start; cost.current = cost.current ? cost.current * 0.8 + ms * 0.2 : ms
      if (++n.current % 12 === 0) { const want = cost.current > 150 ? 0.85 : cost.current < 75 ? 1.12 : 1, d = Math.min(1, Math.max(0.6, dpr.current * want)); if (Math.abs(d - dpr.current) > 0.03) { dpr.current = d; setDpr(d) } }
      window.__frame = Math.round(cost.current); clearTimeout(t); t = setTimeout(invalidate, Math.max(rest.current ? 90 : 16, cost.current * 0.6))
    })
    invalidate(); return () => { before(); after(); clearTimeout(t) }
  }, [gl, invalidate, setDpr, px])
  return null
}
class Guard extends Component {
  state = { bad: false }
  static getDerivedStateFromError() { return { bad: true } }
  render() { return this.state.bad ? <NoGL text="The 3D view could not be loaded. The information beside it still works." /> : this.props.children }
}
const NoGL = ({ text }) => <div className="absolute inset-0 grid place-items-center p-8 text-center text-white/80">{text}</div>
function Progress() { const { active, progress } = useProgress(); return active ? <p role="status" className="absolute inset-x-0 top-1/2 text-center text-sm text-white/80 pointer-events-none">Loading 3D models… {Math.round(progress)}%</p> : null }

/** Shared 3D canvas: soft studio lighting, capped pixel ratio so it stays light on ordinary laptops. */
export default function Stage({ children, camera, label, shadows = false, calm = false, frameloop = 'always', ...rest }) {
  const g = graphics(), soft = g === 'software'
  if (g === 'none') return <NoGL text="This browser has 3D graphics (WebGL 2) turned off. All text and tables still work." />
  return (
    <Guard>
      <Canvas dpr={soft ? 0.75 : [1, 1.6]} camera={camera} shadows={shadows && !soft ? 'percentage' : false} frameloop={soft ? 'demand' : frameloop} aria-label={label} role="img" gl={{ antialias: !soft, powerPreference: 'high-performance', preserveDrawingBuffer: import.meta.env.DEV }} {...rest}>
        {soft && <Pace calm={calm} />}
        <hemisphereLight args={['#ffffff', '#6d8797', 1.5]} />
        <directionalLight position={[4, 7, 5]} intensity={2.4} castShadow={shadows} shadow-mapSize={[1024, 1024]} shadow-camera-left={-9} shadow-camera-right={9} shadow-camera-top={9} shadow-camera-bottom={-9} />
        <directionalLight position={[-5, 3, -4]} intensity={0.8} color="#bfe3ff" />
        <Suspense fallback={null}>{children}</Suspense>
      </Canvas>
      <Progress />
    </Guard>
  )
}
