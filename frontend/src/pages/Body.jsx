import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { ExternalLink } from 'lucide-react'
import Stage from '../three/Stage'
import Body3D from '../three/Body3D'
import { api } from '../api'
import { useLoad } from '../store'
import { fmt, Loading, Problem, Thumb, Title } from '../components/ui'

const ORDER = ['brain', 'eyes', 'lungs', 'heart', 'blood', 'liver', 'stomach', 'kidneys', 'gut', 'muscles', 'bones', 'skin']

export default function Body() {
  const { data, error, reload } = useLoad(() => api('/nutrition/body'), []), [parts, setParts] = useState([]), go = useNavigate()
  const scene = useMemo(() => (parts.length ? { parts, title: '', subject: { type: 'nutrient', color: '#8ef0c6' } } : null), [parts])
  if (error) return <Problem text={error} retry={reload} />
  if (!data) return <Loading />
  return (
    <>
      <Title text="Choose one or more parts. They appear together in the 3D body, with the nutrients that support them.">3D human body</Title>
      <div className="grid gap-5 lg:grid-cols-[1.1fr_1fr] items-start">
        <section className="body3d relative overflow-hidden rounded-2xl text-white h-[62dvh] min-h-[420px] lg:h-[calc(100dvh-170px)] lg:sticky lg:top-6"><Stage camera={{ position: [0.9, 1.1, 5], fov: 30, near: 0.02 }} label={parts.length ? `3D human body showing ${parts.map((p) => data[p].title.toLowerCase()).join(', ')}` : '3D human body'}><Body3D scene={scene} /></Stage></section>
        <div className="space-y-5">
          <div className="flex flex-wrap gap-1.5" role="group" aria-label="Body parts">{ORDER.map((p) => <button key={p} aria-pressed={parts.includes(p)} onClick={() => setParts((x) => (x.includes(p) ? x.filter((y) => y !== p) : [...x, p]))} className={`chip min-h-10 ${parts.includes(p) ? 'chip-on' : ''}`}>{data[p].title}</button>)}</div>
          {parts.toReversed().map((p) => { const b = data[p]; return (
            <section className="card rise" key={p}><h2 className="text-2xl font-bold">{b.title}</h2><p className="mt-2">{b.text}</p>
              <ul className="mt-5 space-y-5">{b.nutrients.map((n) => <li key={n.id} className="border-t border-line pt-4">
                <h3 className="font-bold text-lg">{n.name}{n.kind === 'limit' && <span className="ml-2 text-sm font-semibold text-tomato">limit this one</span>}</h3>
                <p className="text-soft">{n.name} {n.function}. <a className="inline-flex items-center gap-1 text-leafdk font-medium underline" href={n.source} target="_blank" rel="noreferrer">Reference<ExternalLink size={13} aria-hidden /></a></p>
                {n.foods.length > 0 && <div className="grid grid-cols-4 gap-2 mt-3">{n.foods.map((f) => <button key={f.id} onClick={() => go(`/foods?food=${f.id}`)} className="rounded-xl bg-mist p-2 text-center hover:ring-2 ring-leaf"><Thumb id={f.id} size={48} className="mx-auto" /><span className="block text-xs font-semibold mt-1 leading-tight">{f.name}</span><span className="text-xs text-soft">{fmt(f.amount)} {n.unit}</span></button>)}</div>}
              </li>)}</ul>
            </section>) })}
          <p className="text-sm text-soft">Amounts are per USDA serving. This is general education. No single food cures a disease or treats an organ.</p>
        </div>
      </div>
    </>
  )
}
