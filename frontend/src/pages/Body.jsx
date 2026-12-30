import { useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ExternalLink } from 'lucide-react'
import Stage from '../three/Stage'
import BodyModel, { LAYERS } from '../three/BodyModel'
import { api } from '../api'
import { useLoad } from '../store'
import { fmt, Loading, Problem, Thumb, Title } from '../components/ui'

const ORDER = ['brain', 'eyes', 'lungs', 'heart', 'blood', 'liver', 'stomach', 'kidneys', 'gut', 'muscles', 'bones', 'skin']
const NEED = { muscles: 'muscles', bones: 'bones', skin: 'skin' }

export default function Body() {
  const { data, error, reload } = useLoad(() => api('/nutrition/body'), [])
  const [layer, setLayer] = useState('organs'), [sel, setSel] = useState(null)
  const go = useNavigate()
  const choose = (p) => { setSel(p); if (p) setLayer(NEED[p] ?? 'organs') }
  if (error) return <Problem text={error} retry={reload} />
  if (!data) return <Loading />
  const b = sel && data[sel]
  return (
    <>
      <Title text="Click a part of the body to see which nutrients support its normal function.">3D human body</Title>
      <div className="grid gap-5 lg:grid-cols-[1.25fr_1fr] items-start">
        <section className="stage h-[70dvh] min-h-[460px] lg:h-[calc(100dvh-170px)] lg:sticky lg:top-6">
          <Stage camera={{ position: [0.5, 0.95, 3.1], fov: 36, near: 0.01 }} label="Interactive 3D human body"><BodyModel layer={layer} selected={sel} onSelect={choose} /></Stage>
          <div className="absolute left-3 top-3 flex flex-col gap-1.5" role="group" aria-label="Body layer">{Object.entries(LAYERS).map(([k, l]) => <button key={k} aria-pressed={layer === k} onClick={() => { setLayer(k); setSel(k === 'organs' ? null : k) }} className={`rounded-lg px-3 min-h-11 sm:min-h-10 text-sm font-semibold ${layer === k ? 'bg-white text-ink' : 'bg-white/12 hover:bg-white/25'}`}>{l}</button>)}</div>
          <p className="absolute left-4 bottom-3 text-sm text-white/70 pointer-events-none">Drag to turn, scroll or pinch to zoom</p>
        </section>
        <div className="space-y-5">
          <div className="flex flex-wrap gap-1.5" role="group" aria-label="Body part">{ORDER.map((p) => <button key={p} aria-pressed={sel === p} onClick={() => choose(sel === p ? null : p)} className={`chip min-h-10 ${sel === p ? 'chip-on' : ''}`}>{data[p].title}</button>)}</div>
          {!b ? <section className="card"><h2 className="text-xl font-bold">Choose a body part</h2><p className="text-soft mt-2">Click an organ in the 3D model, or use the buttons above. Change the layer to look at muscles, the skeleton or the skin.</p></section>
            : <section className="card rise" key={sel}><h2 className="text-2xl font-bold">{b.title}</h2><p className="mt-2">{b.text}</p>
              <ul className="mt-5 space-y-5">{b.nutrients.map((n) => <li key={n.id} className="border-t border-line pt-4">
                <h3 className="font-bold text-lg">{n.name}{n.kind === 'limit' && <span className="ml-2 text-sm font-semibold text-tomato">limit this one</span>}</h3>
                <p className="text-soft">{n.name} {n.function}. <a className="inline-flex items-center gap-1 text-leafdk font-medium underline" href={n.source} target="_blank" rel="noreferrer">Reference<ExternalLink size={13} aria-hidden /></a></p>
                {n.foods.length > 0 && <div className="grid grid-cols-4 gap-2 mt-3">{n.foods.map((f) => <button key={f.id} onClick={() => go(`/foods?food=${f.id}`)} className="rounded-xl bg-mist p-2 text-center hover:ring-2 ring-leaf"><Thumb id={f.id} size={48} className="mx-auto" /><span className="block text-xs font-semibold mt-1 leading-tight">{f.name}</span><span className="text-xs text-soft">{fmt(f.amount)} {n.unit}</span></button>)}</div>}
              </li>)}</ul>
              <p className="text-sm text-soft mt-5">Amounts are per USDA serving. This is general education. No single food cures a disease or treats an organ.</p>
            </section>}
        </div>
      </div>
    </>
  )
}
