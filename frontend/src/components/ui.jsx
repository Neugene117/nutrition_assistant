import { useId, useMemo, useState } from 'react'
import { AlertTriangle, Search, X } from 'lucide-react'
import { useApp } from '../store'

export const Loading = ({ full }) => <div className={`grid place-items-center text-soft ${full ? 'min-h-dvh' : 'py-24'}`} role="status">Loading…</div>
export const Problem = ({ text, retry }) => (
  <div role="alert" className="rounded-xl bg-tomatolt text-tomato px-4 py-3 flex flex-wrap items-center gap-3"><AlertTriangle size={18} aria-hidden /><span className="flex-1">{text}</span>{retry && <button onClick={retry} className="font-semibold underline min-h-11">Try again</button>}</div>
)
export const Title = ({ children, text, right }) => (
  <div className="mb-6 flex flex-wrap items-end justify-between gap-4"><div><h1 className="text-3xl font-bold tracking-tight">{children}</h1>{text && <p className="text-soft mt-1 max-w-2xl">{text}</p>}</div>{right}</div>
)
export const Thumb = ({ id, size = 48, className = '' }) => <img src={`/thumbs/${id}.webp`} alt="" width={size} height={size} loading="lazy" style={{ width: size, height: size }} className={`object-contain shrink-0 ${className}`} />

export const MACROS = [['protein', 'Protein', 'var(--color-protein)'], ['carbs', 'Carbohydrates', 'var(--color-carbs)'], ['fat', 'Fat', 'var(--color-fat)'], ['fiber', 'Fiber', 'var(--color-fiber)']]
export const fmt = (v) => (v == null ? '–' : v >= 100 ? Math.round(v).toLocaleString('en') : (+v).toFixed(v >= 10 ? 0 : 1).replace(/\.0$/, ''))

export function Bar({ label, value, target, unit, color = 'var(--color-leaf)', limit }) {
  const pct = target ? (100 * value) / target : 0
  const over = limit && pct > 100
  return (
    <div>
      <div className="flex justify-between gap-2 text-sm mb-1"><span className="font-medium">{label}</span><span className="text-soft tabular-nums">{fmt(value)} / {fmt(target)} {unit}<b className={`ml-2 ${over ? 'text-tomato' : 'text-ink'}`}>{Math.round(pct)}%</b></span></div>
      <div className="h-2.5 rounded-full bg-mist overflow-hidden" role="img" aria-label={`${label}: ${Math.round(pct)}% of ${limit ? 'limit' : 'target'}`}><div className="bar-fill h-full rounded-full" style={{ width: `${Math.min(pct, 100)}%`, background: over ? 'var(--color-tomato)' : color }} /></div>
    </div>
  )
}

export function Ring({ value, target, size = 190 }) {
  const r = 42, c = 2 * Math.PI * r, p = Math.min(value / (target || 1), 1)
  return (
    <svg viewBox="0 0 100 100" width={size} height={size} role="img" aria-label={`${Math.round(value)} of ${Math.round(target)} kilocalories`}>
      <circle cx="50" cy="50" r={r} fill="none" stroke="var(--color-mist)" strokeWidth="9" />
      <circle cx="50" cy="50" r={r} fill="none" stroke={value > target * 1.1 ? 'var(--color-tomato)' : 'var(--color-leaf)'} strokeWidth="9" strokeLinecap={p > 0 ? 'round' : 'butt'} strokeDasharray={`${c * p} ${c}`} transform="rotate(-90 50 50)" style={{ transition: 'stroke-dasharray .8s' }} />
      <text x="50" y="50" textAnchor="middle" fontSize="18" fontWeight="700" fill="var(--color-ink)" fontFamily="var(--font-display)">{Math.round(value).toLocaleString('en')}</text>
      <text x="50" y="62" textAnchor="middle" fontSize="6.6" fill="var(--color-soft)">of {Math.round(target).toLocaleString('en')} kcal</text>
    </svg>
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
      {value.length > 0 && <div className="flex flex-wrap gap-1.5 mb-2">{value.map((v) => <button key={v} type="button" onClick={() => toggle(v)} className="chip chip-on" aria-label={`Remove ${byId[v]?.name}`}>{byId[v]?.name}<X size={13} aria-hidden /></button>)}</div>}
      <div className="relative mb-2"><Search size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-soft" aria-hidden /><input id={id} className="field pl-9" placeholder="Search foods" value={q} onChange={(e) => setQ(e.target.value)} /></div>
      <div className={`${height} overflow-auto grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-1.5 pr-1`}>
        {list.map((f) => { const on = value.includes(f.id); return (
          <button key={f.id} type="button" aria-pressed={on} disabled={!on && value.length >= max} onClick={() => toggle(f.id)} className={`flex items-center gap-2 text-left text-sm rounded-lg border px-2 py-1.5 min-h-11 disabled:opacity-40 ${on ? 'border-leaf bg-leaflt' : 'border-line hover:border-leaf'}`}><Thumb id={f.id} size={30} />{f.name}</button>) })}
        {!list.length && <p className="text-soft text-sm col-span-full py-4">No food matches “{q}”.</p>}
      </div>
    </div>
  )
}
