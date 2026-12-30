import { lazy, Suspense, useRef, useState } from 'react'
import { LogOut } from 'lucide-react'
import Stage from './three/Stage'
import BodyModel, { LAYERS } from './three/BodyModel'
import Assistant from './pages/Assistant'
import { Loading, Problem } from './components/ui'
import { useApp } from './store'

const Login = lazy(() => import('./pages/Login'))
const NAME = { brain: 'brain', eyes: 'eyes', lungs: 'lungs', heart: 'heart', blood: 'blood', liver: 'liver', stomach: 'stomach', kidneys: 'kidneys', gut: 'intestines', muscles: 'muscles', bones: 'bones', skin: 'skin' }
const LAYER = { muscles: 'muscles', bones: 'bones', skin: 'skin' }

/** The whole app for normal users: ask questions on the left, see the 3D body on the right. */
export default function Simple() {
  const { me, ready, error, reload, logout } = useApp()
  const [layer, setLayer] = useState('organs'), [sel, setSel] = useState(null)
  const chat = useRef()
  if (!ready) return <Loading full />
  if (error) return <div className="p-8 max-w-xl mx-auto"><Problem text={error} retry={reload} /></div>
  if (!me) return <Suspense fallback={<Loading full />}><Login /></Suspense>
  const show = (p) => { setSel(p); setLayer(LAYER[p] ?? 'organs') }
  const pick = (p) => { show(p); chat.current?.ask(`Which nutrients are good for the ${NAME[p]}?`) }
  return (
    <div className="h-dvh flex flex-col">
      <header className="bg-deep text-white px-4 sm:px-6 h-15 shrink-0 flex items-center justify-between">
        <h1 className="flex items-center gap-2.5 font-bold text-lg"><img src="/thumbs/apple.webp" alt="" className="w-9 h-9" />Nutrition Assistant</h1>
        <button onClick={logout} className="flex items-center gap-2 min-h-11 px-2 text-white/85 hover:text-white"><LogOut size={18} aria-hidden />Log out</button>
      </header>
      <main className="flex-1 min-h-0 p-3 sm:p-5 flex flex-col-reverse lg:grid lg:grid-cols-2 gap-3 sm:gap-5">
        <div className="flex-1 min-h-0"><Assistant simple askRef={chat} onAnswer={(r) => r.body_part && show(r.body_part)} /></div>
        <section aria-label="3D human body" className="stage h-[34dvh] shrink-0 lg:h-auto">
          <Stage camera={{ position: [0.5, 0.95, 3.1], fov: 36, near: 0.01 }} label="Interactive 3D human body"><BodyModel layer={layer} selected={sel} onSelect={pick} /></Stage>
          <div className="absolute left-3 top-3 flex flex-col gap-1.5" role="group" aria-label="Body layer">{Object.entries(LAYERS).map(([k, l]) => <button key={k} aria-pressed={layer === k} onClick={() => { setLayer(k); setSel(null) }} className={`rounded-lg px-3 min-h-10 text-sm font-semibold ${layer === k ? 'bg-white text-ink' : 'bg-white/12 hover:bg-white/25'}`}>{l}</button>)}</div>
          {sel && <div className="absolute right-3 top-3 flex items-center gap-2 rise"><span className="font-display font-bold text-lg capitalize">{NAME[sel]}</span><button className="rounded-lg bg-white/12 hover:bg-white/25 px-3 min-h-10 text-sm font-semibold" onClick={() => { setSel(null); setLayer('organs') }}>Whole body</button></div>}
          <p className="hidden lg:block absolute left-4 bottom-3 text-sm text-white/70 pointer-events-none">Click a body part to ask about it. Drag to turn, scroll to zoom.</p>
        </section>
      </main>
    </div>
  )
}
