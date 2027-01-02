import { useEffect, useMemo, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { AnimatePresence, motion } from 'motion/react'
import { Camera, ChevronLeft, ChevronRight, Search } from 'lucide-react'
import Stage from '../three/Stage'
import Turntable from '../three/Turntable'
import { api, localDay, post } from '../api'
import { useApp, useLoad } from '../store'
import { Facts, Problem, Thumb } from '../components/ui'
import { Fit, OUT, SPRING, Writing } from '../components/motion'
import { tone } from '../components/tone'
import { MealSelect } from './Tracker'

const GROUPS = { all: 'All foods', protein: 'Protein', dairy: 'Dairy', nuts: 'Nuts and seeds', grain: 'Grains', starchy: 'Starchy', vegetable: 'Vegetables', fruit: 'Fruit', fat: 'Fats', sweet: 'Sweets', fast_food: 'Fast food' }
// the order of a printed food label
const MAIN = [['Total fat', 'fat', 1], ['Saturated fat', 'sat_fat', 0], ['Sodium', 'sodium', 1], ['Total carbohydrate', 'carbs', 1], ['Fiber', 'fiber', 0], ['Total sugars', 'sugars', 0], ['Protein', 'protein', 1]]
const named = (n) => n.toLowerCase().replace(/vitamin (\w+)/, (_, x) => 'vitamin ' + x.toUpperCase())
const split = (n) => { const m = n.match(/^(.*?)\s*\((.*)\)$/); return m ? [m[1], m[2]] : [n, ''] }

/** Finds a food from a picture. The result appears under the search field. */
function Photo({ onPick }) {
  const [res, setRes] = useState(null), [url, setUrl] = useState(''), [err, setErr] = useState(''), [busy, setBusy] = useState(false), [hint, setHint] = useState('')
  useEffect(() => () => url && URL.revokeObjectURL(url), [url])
  const send = async (file) => {
    if (!file) return
    setUrl(URL.createObjectURL(file)); setBusy(true); setErr(''); setRes(null)
    const form = new FormData(); form.append('file', file); form.append('hint', hint)
    try { setRes(await api('/images/recognise', { method: 'POST', form })) } catch (e) { setErr(e.message) } finally { setBusy(false) }
  }
  return (
    <section className="tool mt-20 grid md:grid-cols-[minmax(0,1fr)_minmax(0,1.35fr)] gap-x-14 gap-y-7 sm:p-10!">
      <div className="space-y-5">
        <h2 className="text-[2rem]! font-extrabold!">Find a food from a photo</h2>
        <p className="text-soft">The model runs on your own server and knows about 20 foods. It never records anything without you.</p>
        <div><label className="label" htmlFor="hint">Hint (optional)</label><input id="hint" className="field" maxLength={120} placeholder="for example: fruit from my lunch, orange" value={hint} onChange={(e) => setHint(e.target.value)} /></div>
        <label className="btn-main relative cursor-pointer focus-within:outline-2 focus-within:outline-offset-2"><Camera size={19} aria-hidden />{busy ? 'Looking…' : 'Choose a photo'}<input type="file" accept="image/*" className="absolute inset-0 opacity-0 cursor-pointer" aria-label="Choose a food photo" onChange={(e) => { send(e.target.files[0]); e.target.value = '' }} /></label>
      </div>
      {(url || err) && <div className="grid sm:grid-cols-[12rem_minmax(0,1fr)] gap-7 items-start">
        {url && <motion.div key={url} initial={{ rotate: -5, y: -24, opacity: 0 }} animate={{ rotate: -1.5, y: 0, opacity: 1 }} transition={SPRING} className="bg-white p-2 pb-7 shadow-sheet relative overflow-hidden"><img src={url} alt="Your upload" className="w-full aspect-square object-cover" />{busy && <motion.i className="absolute inset-x-2 h-1 bg-maize" animate={{ top: ['4%', '82%', '4%'] }} transition={{ duration: 1.8, repeat: Infinity, ease: 'easeInOut' }} />}</motion.div>}
        <div className="min-w-0">{err && <Problem text={err} />}{res && <><p className="font-extrabold text-[1.5rem] tracking-[-.02em] leading-tight">{res.message}</p><ul className="mt-4 border-t-[1.5px] border-ink divide-y divide-line">{res.candidates.filter((c) => c.certainty >= 0.05).map((c, i) => <motion.li key={c.food_id} initial={{ opacity: 0, x: 18 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.45, ease: OUT, delay: i * 0.07 }}><button onClick={() => onPick(c.food_id)} className="w-full flex items-center gap-4 py-2 text-left group"><Thumb id={c.food_id} size={68} /><span className="flex-1"><b className="group-hover:underline underline-offset-4">{c.name}</b><span className="block text-[.95rem] text-soft">{Math.round(c.certainty * 100)}% certain, seen in {c.region}</span></span></button></motion.li>)}</ul><p className="text-[.88rem] text-soft mt-3">Raw model labels: {res.model_labels.map((l) => `${l.label} ${Math.round(l.probability * 100)}%`).join(', ')}</p></>}</div>
      </div>}
    </section>
  )
}

/** Grams, set on a ruler like the scale of a kitchen balance. */
function Ruler({ value, onChange, max }) {
  return <input type="range" aria-label="Amount on the ruler" min="5" max={max} step="5" value={Math.min(max, value || 5)} onChange={(e) => onChange(+e.target.value)} className="ruler" />
}

export default function Foods() {
  const { foods, byId, say } = useApp()
  const [params, setParams] = useSearchParams(), top = useRef()
  const id = byId[params.get('food')] ? params.get('food') : 'mango', food = byId[id]
  const [q, setQ] = useState(''), [group, setGroup] = useState('all'), [grams, setGrams] = useState(food.serving_g), [meal, setMeal] = useState('lunch'), [hits, setHits] = useState(null)
  useEffect(() => setGrams(byId[id].serving_g), [id, byId])
  const ok = grams > 0 && grams <= 3000
  const { data: a, error } = useLoad(() => api(`/nutrition/foods/${id}?grams=${ok ? grams : food.serving_g}`), [id, ok ? grams : 0])
  const keep = useRef(null); if (a) keep.current = a; const d = a ?? keep.current // the old numbers stay until the new ones are there, then they roll
  const pick = (f) => { setParams({ food: f }); top.current?.scrollIntoView({ block: 'start', behavior: 'smooth' }) }
  // the server also understands misspelled and local names, such as "ugali" or "bananna"
  useEffect(() => { if (q.trim().length < 3) { setHits(null); return } const t = setTimeout(() => api(`/foods/search?q=${encodeURIComponent(q)}`).then(setHits).catch(() => {}), 250); return () => clearTimeout(t) }, [q])
  const list = useMemo(() => {
    const s = q.trim().toLowerCase(), local = foods.filter((f) => f.name.toLowerCase().includes(s))
    const extra = s.length >= 3 && hits ? hits.matches.filter((m) => !local.some((l) => l.id === m.id)) : []
    return [...local, ...extra].filter((f) => group === 'all' || f.group === group)
  }, [foods, q, group, hits])
  const order = useMemo(() => foods.map((f) => f.id), [foods]), step = (n) => setParams({ food: order[(order.indexOf(id) + n + order.length) % order.length] })
  const add = async () => { try { await post('/reports/meals', { day: localDay(), meal_type: meal, items: [{ food_id: id, grams: +grams }] }); say(`${food.name} (${grams} g) added to today's ${meal}`) } catch (e) { say(e.message, true) } }
  const m = Object.fromEntries((d?.nutrients ?? []).map((n) => [n.id, n])), [name, how] = split(food.name)
  const row = ([label, n, strong, sub]) => ({ name: label, amount: n.reported ? n.amount : undefined, unit: n.unit, value: 'no data', pct: n.reported ? n.dv_percent : null, strong, sub, bad: n.kind === 'limit' && n.dv_percent >= 20 })
  return (
    <div ref={top} className="scroll-mt-15">
      <section style={{ '--tone': tone(food.color) }} className="paper relative grid xl:grid-cols-[minmax(0,1fr)_350px] xl:min-h-dvh">
        <div className="relative h-[66dvh] min-h-100 xl:h-dvh xl:sticky xl:top-0 overflow-hidden">
          <Fit text={name} max={330} className="absolute inset-x-5 sm:inset-x-10 top-7 sm:top-11" />
          <div className="absolute inset-0 cursor-grab active:cursor-grabbing"><Stage studio shadows span={4} camera={{ position: [0, 1.5, 4.35], fov: 27 }} label={`3D model of ${food.name}`}><Turntable id={id} order={order} /></Stage></div>
          <div className="absolute inset-x-5 sm:inset-x-10 bottom-5 sm:bottom-8 flex items-end justify-between gap-4 pointer-events-none">
            <p className="leading-snug"><b className="block text-[1.15rem] first-letter:uppercase">{how || GROUPS[food.group]}</b>Drag to turn it. Scroll to come closer.</p>
            <div className="flex gap-2 pointer-events-auto"><button aria-label="Previous food" onClick={() => step(-1)} className="grid place-items-center size-13 rounded-full bg-ink text-white active:scale-90 transition-transform"><ChevronLeft size={24} /></button><button aria-label="Next food" onClick={() => step(1)} className="grid place-items-center size-13 rounded-full bg-ink text-white active:scale-90 transition-transform"><ChevronRight size={24} /></button></div>
          </div>
        </div>
        <div className="px-5 pb-8 sm:px-10 xl:px-0 xl:pr-8 xl:py-9 space-y-5 w-full max-w-md xl:max-w-none xl:self-center">
          {error && <Problem text={error} />}
          {d ? <Facts className="shadow-sheet" top={<p className="flex justify-between font-extrabold text-base gap-3"><span>Serving size</span><span className="text-right">{+grams === food.serving_g ? `${food.serving_label} (${food.serving_g}g)` : `${ok ? grams : food.serving_g}g`}</span></p>} kcal={m.kcal.reported ? m.kcal.amount : '–'} rows={MAIN.map(([l, k, s]) => row([l, m[k], !!s, !s]))} minor={d.nutrients.filter((n) => n.kind === 'benefit' && !['fiber', 'protein'].includes(n.id)).map((n) => row([n.name, n]))}
            note={<><p>The % Daily Value shows how much a nutrient in this amount of food adds to a daily diet of 2,000 calories.</p><p className="mt-1">{d.source.name}, item {d.source.ndb}: {d.source.description}</p></>} /> : <Writing />}
          <div className="bg-white p-4 shadow-sheet">
            <div className="flex items-center justify-between gap-3"><label className="font-bold" htmlFor="g">Amount in grams</label><input id="g" type="number" min="1" max="3000" className="w-24 text-right text-[1.9rem] font-black tracking-[-.04em] leading-none bg-transparent outline-none focus:bg-maizelt num" value={grams} onChange={(e) => setGrams(e.target.value)} /></div>
            <Ruler value={+grams} onChange={setGrams} max={Math.max(500, food.serving_g * 2)} />
            <div className="flex justify-between items-center text-[.95rem]"><button className="link min-h-9" onClick={() => setGrams(food.serving_g)}>1 serving = {food.serving_g} g</button>{!ok && <p className="text-tomato font-semibold">Enter 1 to 3000 g.</p>}</div>
            <div className="flex gap-2 mt-2.5"><MealSelect value={meal} onChange={setMeal} /><button className="btn-main flex-1 px-3!" disabled={!ok} onClick={add}>I ate this today</button></div>
          </div>
        </div>
      </section>

      <div className="px-5 sm:px-10 lg:px-14 py-14 max-w-[1320px]">
        {d && <div className="grid md:grid-cols-2 gap-x-14 gap-y-10">
          <section><h2 className="text-[2rem]! font-extrabold!">What one serving offers</h2>
            {d.benefits.length ? <ul className="mt-4 border-t-[1.5px] border-ink divide-y divide-line">{d.benefits.slice(0, 5).map((b) => <li key={b.nutrient} className="py-3"><b>{b.level === 'high' ? 'High in' : 'Source of'} {named(b.name)}.</b> {b.text}</li>)}</ul> : <p className="mt-4 text-soft">One serving gives less than 10% of the Daily Value of every tracked nutrient.</p>}</section>
          {d.warnings.length > 0 && <section><h2 className="text-[2rem]! font-extrabold!">Good to know</h2><ul className="mt-4 border-t-[1.5px] border-ink divide-y divide-line">{d.warnings.map((w) => <li key={w} className="py-3">{w}</li>)}</ul></section>}
        </div>}

        <section className="mt-20">
          <h1>Food explorer</h1>
          <div className="relative max-w-2xl mt-7"><Search size={23} className="absolute left-0 top-1/2 -translate-y-1/2" aria-hidden /><input className="line-field pl-9! min-h-14! text-[1.3rem]!" aria-label="Search foods" placeholder="Search, also by local name or with a typing error" value={q} onChange={(e) => setQ(e.target.value)} /></div>
          {hits?.status === 'probable' && q.length >= 3 && <p className="mt-3 text-soft">“{q}” is not an exact name. Closest match is {Math.round(hits.certainty * 100)}% certain.</p>}
          <div className="flex flex-wrap gap-2 mt-6 mb-9">{Object.entries(GROUPS).map(([k, l]) => <button key={k} onClick={() => setGroup(k)} aria-pressed={group === k} className={`chip ${group === k ? 'chip-on' : ''}`}>{l}</button>)}</div>
          <motion.div layout className="grid grid-cols-[repeat(auto-fill,minmax(150px,1fr))] gap-x-5 gap-y-8"><AnimatePresence mode="popLayout" initial={false}>{list.map((f) => <motion.button layout key={f.id} initial={{ opacity: 0, scale: 0.86 }} animate={{ opacity: 1, scale: 1 }} exit={{ opacity: 0, scale: 0.86 }} transition={{ ...SPRING, opacity: { duration: 0.2 } }} onClick={() => pick(f.id)} aria-pressed={f.id === id} className="group text-left min-w-0">
            <span className={`relative grid place-items-center aspect-square transition-colors duration-300 ${f.id === id ? 'bg-sky' : 'bg-haze group-hover:bg-sky'}`}><Thumb id={f.id} size={190} className="w-[92%]! h-auto! transition-transform duration-500 ease-out group-hover:scale-110 group-hover:-rotate-3" /></span>
            <span className="block font-bold mt-2.5 leading-tight">{f.name}</span> <span className="text-soft text-[.95rem]">{f.kcal} kcal</span></motion.button>)}</AnimatePresence></motion.div>
          {!list.length && <p>I do not know “{q}”, so I will not guess its nutrients.{hits?.suggestions?.length > 0 && <> Did you mean {hits.suggestions.map((s) => <button key={s.food_id} className="chip mx-1" onClick={() => pick(s.food_id)}>{s.name}</button>)}?</>}</p>}
        </section>
        <Photo onPick={pick} />
      </div>
    </div>
  )
}
