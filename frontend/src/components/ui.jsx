import { V } from '../version'
import { useId, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Check, Search, X } from 'lucide-react'
import { useApp } from '../store'
import { OUT, Roll, SPRING, Writing } from './motion'

/** The mark: the three rules of a food label. */
export const Brand = ({ className = '' }) => (
  <span className={`flex items-center gap-2.5 font-extrabold text-[1.1rem] tracking-[-.03em] whitespace-nowrap ${className}`}>
    <svg viewBox="0 0 28 28" className="size-7 shrink-0" aria-hidden><path d="M0 0h28v12H0zM0 15.5h28v6H0zM0 25h28v3H0z" /></svg>Nutrition Assistant
  </span>
)
export const Loading = ({ full }) => <div className={`grid place-items-center ${full ? 'min-h-dvh paper' : 'py-28'}`}><Writing label="Loading…" /></div>
export const Problem = ({ text, retry }) => (
  <div role="alert" className="bg-tomatolt text-tomato px-4 py-3 flex flex-wrap items-center gap-3 shadow-[inset_5px_0_0_var(--color-tomato)]"><span className="flex-1 font-medium">{text}</span>{retry && <button onClick={retry} className="font-semibold underline underline-offset-4 min-h-11">Try again</button>}</div>
)
export const Title = ({ children, text, right }) => (
  <div className="mb-10 flex flex-wrap items-end justify-between gap-x-8 gap-y-5"><div><h1>{children}</h1>{text && <p className="text-soft text-[1.1rem] leading-snug mt-3.5 max-w-[58ch]">{text}</p>}</div>{right}</div>
)
/** Photographs of the 3D foods, in two sizes. */
export const Thumb = ({ id, size = 48, className = '' }) => <img src={`/thumbs/${id}.webp${V}`} alt="" width={size} height={size} loading="lazy" decoding="async" draggable={false} style={{ width: size, height: size }} className={`object-contain shrink-0 ${className}`} />
export const Photo = ({ id, alt = '', className = '' }) => <img src={`/photos/${id}.webp${V}`} alt={alt} width={760} height={760} decoding="async" draggable={false} className={`object-contain ${className}`} />

export const MACROS = [['protein', 'Protein', 'var(--color-protein)'], ['carbs', 'Carbohydrates', 'var(--color-carbs)'], ['fat', 'Fat', 'var(--color-fat)'], ['fiber', 'Fiber', 'var(--color-fiber)']]
export const fmt = (v) => (v == null ? '–' : v >= 100 ? Math.round(v).toLocaleString('en') : (+v).toFixed(v >= 10 ? 0 : 1).replace(/\.0$/, ''))
export const part = (v, t) => (t ? Math.round((100 * v) / t) : 0)
const Grow = ({ to, className = '', style, delay = 0 }) => <motion.div className={className} style={{ ...style, transformOrigin: 'left' }} initial={{ width: 0 }} animate={{ width: `${to}%` }} transition={{ duration: 0.95, ease: OUT, delay }} />

export function Bar({ label, value, target, unit, color = 'var(--color-ink)', limit }) {
  const pct = part(value, target), over = limit && pct > 100
  return (
    <div>
      <div className="flex justify-between items-baseline gap-2 text-[.95rem] mb-1.5"><span className="font-semibold">{label}</span><span className="text-soft"><Roll value={value} format={fmt} /> of {fmt(target)} {unit}<b className={`ml-2.5 inline-block min-w-11 text-right ${over ? 'text-tomato' : 'text-ink'}`}><Roll value={pct} from={0} format={(v) => `${Math.round(v)}%`} /></b></span></div>
      <div className="h-2 bg-haze overflow-hidden" role="img" aria-label={`${label}: ${pct}% of ${limit ? 'limit' : 'target'}`}><Grow to={Math.min(pct, 100)} className="h-full" style={{ background: over ? 'var(--color-tomato)' : color }} /></div>
    </div>
  )
}

/** Energy of the day as one line, split by the nutrients it came from. */
export function Energy({ totals, targets, children }) {
  const kcal = totals.kcal, goal = targets.kcal || 1, full = Math.max(kcal * 1.02, goal), left = Math.round(goal - kcal)
  const from = [['protein', 4], ['carbs', 4], ['fat', 9]].map(([k, f]) => [MACROS.find((m) => m[0] === k), totals[k] * f]), sum = from.reduce((a, x) => a + x[1], 0) || 1
  return (
    <section aria-label="Energy">
      <div className="flex flex-wrap items-end justify-between gap-x-6 gap-y-1">
        <p className="leading-none"><b className="font-black text-[4.4rem] sm:text-[7rem] tracking-[-.055em] leading-[.82] [font-stretch:88%]"><Roll value={kcal} from={0} /></b><span className="text-soft text-lg ml-3.5">of {Math.round(goal).toLocaleString('en')} kcal</span></p>
        <p className="text-lg pb-1"><b><Roll value={Math.abs(left)} /> kcal</b> <span className="text-soft">{left >= 0 ? 'left' : 'over your target'}</span></p>
      </div>
      <div className="relative mt-5 h-7 bg-haze flex" role="img" aria-label={`${Math.round(kcal)} of ${Math.round(goal)} kilocalories`}>
        {kcal > 0 && from.map(([[k, l, c], v], i) => <motion.i key={k} title={`${l}: ${Math.round((v / sum) * 100)}% of the energy`} className="block h-full" style={{ background: c }} initial={{ width: 0 }} animate={{ width: `${(v / sum) * (kcal / full) * 100}%` }} transition={{ duration: 1, ease: OUT, delay: i * 0.09 }} />)}
        {kcal > goal && <i className="absolute -inset-y-2 w-0.75 bg-ink" style={{ left: `${(goal / full) * 100}%` }} />}
      </div>
      {children}
      <dl className="grid grid-cols-2 lg:grid-cols-4 gap-x-8 gap-y-5 mt-7">
        {MACROS.map(([k, l, c]) => <div key={k} className="border-t-[1.5px] border-ink pt-2.5"><dt className="flex items-center gap-2 font-semibold"><i className="size-3" style={{ background: c }} />{l}</dt><dd className="mt-1"><b className="text-[1.9rem] font-extrabold tracking-[-.03em] leading-none"><Roll value={totals[k]} from={0} format={fmt} /></b> <span className="text-soft">of {fmt(targets[k])} g, {part(totals[k], targets[k])}%</span></dd></div>)}
      </dl>
    </section>
  )
}

/** The black-and-white food label. rows: { name, amount, unit, pct, sub, strong, bad } */
export function Facts({ title = 'Nutrition Facts', top, small = 'Amount per serving', word = 'Calories', kcal, head = '% Daily Value', rows, minor = [], note, className = '' }) {
  const Row = ({ r }) => (
    <li className={`relative flex justify-between gap-3 border-t border-ink/75 py-[4px] ${r.sub ? 'ml-4' : ''}`}>
      <span><span className={r.strong ? 'font-extrabold' : ''}>{r.name}</span> {r.amount != null ? <Roll value={r.amount} format={(v) => `${fmt(v)}${r.unit ?? ''}`} /> : r.value}</span>
      <b className={`font-extrabold ${r.bad ? 'text-tomato' : ''}`}>{r.pct == null ? '' : <Roll value={r.pct} format={(v) => `${Math.round(v)}%`} />}</b>
    </li>)
  return (
    <section aria-label={title} className={`border-2 border-ink bg-white p-2.5 text-[.95rem] leading-snug ${className}`}><div className="facts">
      <h2 className="facts-title">{title}</h2>
      <div className="border-t border-ink mt-1.5 pt-1.5">{top}</div>
      <div className="h-2.5 bg-ink mt-2" />
      <p className="font-extrabold text-sm mt-1.5">{small}</p>
      <p className="flex justify-between items-end font-black leading-none -mt-0.5"><span className="text-[2rem] tracking-[-.035em]">{word}</span><span className="text-[3rem] tracking-[-.05em]">{typeof kcal === 'number' ? <Roll value={kcal} format={fmt} /> : kcal}</span></p>
      <div className="h-1.5 bg-ink mt-1" />
      <p className="text-right font-extrabold text-sm py-0.5">{head}</p>
      <ul>{rows.map((r) => <Row key={r.name} r={r} />)}</ul>
      {minor.length > 0 && <><div className="h-2.5 bg-ink" /><ul className="[&>li:first-child]:border-0">{minor.map((r) => <Row key={r.name} r={r} />)}</ul></>}
      {note && <><div className="h-1.5 bg-ink" /><div className="text-[.8rem] leading-snug pt-1.5">{note}</div></>}
    </div></section>
  )
}

/** Searchable food chooser. value is a list of food ids. */
export function FoodPicker({ value, onChange, max = 99, label = 'Foods', filter, height = 'max-h-64' }) {
  const { foods, byId } = useApp()
  const [q, setQ] = useState('')
  const id = useId()
  const list = useMemo(() => foods.filter((f) => (!filter || filter(f)) && (f.name + f.group).toLowerCase().includes(q.toLowerCase())), [foods, q, filter])
  const toggle = (f) => onChange(value.includes(f) ? value.filter((x) => x !== f) : value.length < max ? [...value, f] : value)
  return (
    <div>
      <label htmlFor={id} className="label">{label} <span className="text-soft font-normal">({value.length}{max < 99 ? ` of ${max}` : ''} chosen)</span></label>
      <div className="flex flex-wrap gap-1.5 mb-2.5 empty:hidden"><AnimatePresence mode="popLayout" initial={false}>{value.map((v) => <motion.button layout key={v} type="button" initial={{ scale: 0.8, opacity: 0 }} animate={{ scale: 1, opacity: 1 }} exit={{ scale: 0.8, opacity: 0 }} transition={SPRING} onClick={() => toggle(v)} className="chip chip-on pl-1.5!" aria-label={`Remove ${byId[v]?.name}`}><Thumb id={v} size={30} />{byId[v]?.name}<X size={14} aria-hidden /></motion.button>)}</AnimatePresence></div>
      <div className="relative"><Search size={18} className="absolute left-3.5 top-1/2 -translate-y-1/2 text-soft" aria-hidden /><input id={id} className="field pl-10.5" placeholder="Search foods" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      <div className={`${height} overflow-auto bg-white divide-y divide-line shadow-[inset_0_0_0_1.5px_var(--color-edge)] -mt-px p-px`}>
        {list.map((f) => { const on = value.includes(f.id); return (
          <button key={f.id} type="button" aria-pressed={on} disabled={!on && value.length >= max} onClick={() => toggle(f.id)} className={`w-full flex items-center gap-3 text-left px-3 py-1 min-h-13 disabled:opacity-40 transition-colors ${on ? 'font-semibold bg-maizelt' : 'enabled:hover:bg-haze'}`}><Thumb id={f.id} size={46} /><span className="flex-1">{f.name}</span>{on && <Check size={18} aria-hidden />}</button>) })}
        {!list.length && <p className="text-soft p-4">No food matches “{q}”.</p>}
      </div>
    </div>
  )
}
