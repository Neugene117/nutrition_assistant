import { useMemo, useState } from 'react'
import { useNavigate } from 'react-router-dom'
import { AnimatePresence, motion } from 'motion/react'
import Stage, { graphics } from '../three/Stage'
import Body3D from '../three/Body3D'
import { api } from '../api'
import { useLoad } from '../store'
import { fmt, Loading, Problem, Thumb } from '../components/ui'
import { OUT } from '../components/motion'

const ORDER = ['brain', 'eyes', 'lungs', 'heart', 'blood', 'liver', 'stomach', 'kidneys', 'gut', 'muscles', 'bones', 'skin']

export default function Body() {
  const { data, error, reload } = useLoad(() => api('/nutrition/body'), []), [parts, setParts] = useState([]), go = useNavigate()
  const scene = useMemo(() => (parts.length ? { parts, title: '', subject: { type: 'nutrient', color: '#2f9a5c' } } : null), [parts])
  if (error) return <div className="p-10"><Problem text={error} retry={reload} /></div>
  if (!data) return <Loading />
  return (
    <div className="grid lg:grid-cols-[minmax(0,1.05fr)_minmax(0,1fr)] items-start">
      <section className="body3d paper relative overflow-hidden h-[62dvh] min-h-[430px] lg:h-dvh lg:sticky lg:top-0"><Stage still={graphics() !== 'gpu' && !parts.length} camera={{ position: [0.9, 1.1, 5], fov: 30, near: 0.02 }} label={parts.length ? `3D human body showing ${parts.map((p) => data[p].title.toLowerCase()).join(', ')}` : '3D human body'}><Body3D scene={scene} /></Stage></section>
      <div className="px-5 py-9 sm:px-10 lg:py-14 space-y-10">
        <div><h1>3D human body</h1><p className="text-soft text-[1.1rem] leading-snug mt-3.5">Choose one or more parts. They appear together in the 3D body, with the nutrients that support them.</p></div>
        <div className="flex flex-wrap gap-2" role="group" aria-label="Body parts">{ORDER.map((p) => <button key={p} aria-pressed={parts.includes(p)} onClick={() => setParts((x) => (x.includes(p) ? x.filter((y) => y !== p) : [...x, p]))} className={`chip min-h-11! ${parts.includes(p) ? 'chip-on' : ''}`}>{data[p].title}</button>)}</div>
        <AnimatePresence mode="popLayout" initial={false}>{parts.toReversed().map((p) => { const b = data[p]; return (
          <motion.section layout="position" key={p} initial={{ opacity: 0, x: 46 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: 30, transition: { duration: 0.18 } }} transition={{ duration: 0.6, ease: OUT }}><div className="bar-rule" /><h2 className="text-[2.6rem]! font-extrabold! tracking-[-.04em]! leading-none! mt-3.5">{b.title}</h2><p className="mt-3 text-[1.1rem]">{b.text}</p>
            <ul className="mt-6">{b.nutrients.map((n) => <li key={n.id} className="border-t-[1.5px] border-ink py-4">
              <h3 className="text-[1.25rem]!">{n.name}{n.kind === 'limit' && <span className="ml-2 text-tomato">Limit this one</span>}</h3>
              <p className="mt-0.5">{n.name} {n.function}. <a className="link" href={n.source} target="_blank" rel="noreferrer">Reference</a></p>
              {n.foods.length > 0 && <div className="grid grid-cols-4 gap-2 mt-2">{n.foods.map((f) => <button key={f.id} onClick={() => go(`/foods?food=${f.id}`)} className="group text-left min-w-0"><Thumb id={f.id} size={130} className="w-full! h-auto! transition-transform duration-500 ease-out group-hover:scale-110" /><span className="block text-[.92rem] font-semibold leading-tight group-hover:underline underline-offset-4">{f.name}</span><span className="text-[.92rem] text-soft">{fmt(f.amount)} {n.unit}</span></button>)}</div>}
            </li>)}</ul>
          </motion.section>) })}</AnimatePresence>
        <p className="text-[.95rem] text-soft">Amounts are per USDA serving. This is general education. No single food cures a disease or treats an organ.</p>
      </div>
    </div>
  )
}
