import { Component, Suspense, useEffect } from 'react'
import { Canvas, useThree } from '@react-three/fiber'
import { useProgress } from '@react-three/drei'

/** Checks once what this computer can draw: 'none', 'software' (no suitable graphics chip, the processor draws) or 'gpu'. Three.js needs WebGL 2. */
let found
function graphics() {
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
/** Draws a few frames per second, so a processor that draws 3D itself still has time for clicks and typing. */
function SlowTicker({ ms = 200 }) {
  const invalidate = useThree((s) => s.invalidate)
  useEffect(() => { const t = setInterval(() => invalidate(), ms); return () => clearInterval(t) }, [invalidate, ms])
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
export default function Stage({ children, camera, label, shadows = false, frameloop = 'always', ...rest }) {
  const g = graphics(), soft = g === 'software'
  if (g === 'none') return <NoGL text="This browser has 3D graphics (WebGL 2) turned off. All text and tables still work." />
  return (
    <Guard>
      <Canvas dpr={soft ? 0.6 : [1, 1.6]} camera={camera} shadows={shadows && !soft ? 'percentage' : false} frameloop={soft ? 'demand' : frameloop} aria-label={label} role="img" gl={{ antialias: !soft, powerPreference: 'high-performance', preserveDrawingBuffer: import.meta.env.DEV }} {...rest}>
        {soft && <SlowTicker />}
        <hemisphereLight args={['#ffffff', '#6d8797', 1.5]} />
        <directionalLight position={[4, 7, 5]} intensity={2.4} castShadow={shadows} shadow-mapSize={[1024, 1024]} shadow-camera-left={-9} shadow-camera-right={9} shadow-camera-top={9} shadow-camera-bottom={-9} />
        <directionalLight position={[-5, 3, -4]} intensity={0.8} color="#bfe3ff" />
        <Suspense fallback={null}>{children}</Suspense>
      </Canvas>
      <Progress />
    </Guard>
  )
}
