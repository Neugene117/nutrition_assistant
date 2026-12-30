import { useEffect, useMemo, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { ContactShadows, OrbitControls } from '@react-three/drei'
import { Camera, Plus, Search, TriangleAlert } from 'lucide-react'
import Stage from '../three/Stage'
import FoodModel from '../three/FoodModel'
import { api, localDay, post } from '../api'
import { useApp, useLoad } from '../store'
import { fmt, Problem, Thumb, Title } from '../components/ui'
import { MealSelect } from './Tracker'

const GROUPS = { all: 'All', protein: 'Protein', dairy: 'Dairy', nuts: 'Nuts and seeds', grain: 'Grains', starchy: 'Starchy', vegetable: 'Vegetables', fruit: 'Fruit', fat: 'Fats', sweet: 'Sweets', fast_food: 'Fast food' }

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
    <section className="card mt-5">
      <h2 className="text-xl font-bold">Find a food from a photo</h2>
      <div className="grid md:grid-cols-[1fr_1.4fr] gap-5 mt-3">
        <div className="space-y-3">
          <div><label className="label" htmlFor="hint">Hint (optional)</label><input id="hint" className="field" maxLength={120} placeholder="for example: fruit from my lunch, orange" value={hint} onChange={(e) => setHint(e.target.value)} /></div>
          <label className="btn-main w-full relative"><Camera size={18} aria-hidden />{busy ? 'Looking…' : 'Choose a photo'}<input type="file" accept="image/*" className="absolute inset-0 opacity-0 cursor-pointer" aria-label="Choose a food photo" onChange={(e) => { send(e.target.files[0]); e.target.value = '' }} /></label>
          <p className="text-sm text-soft">The model runs on your own server and knows about 20 foods. It never records anything without you.</p>
        </div>
        <div className="flex gap-4 items-start min-h-32">
          {url && <img src={url} alt="Your upload" className="w-32 h-32 object-cover rounded-xl" />}
          <div className="flex-1">{err && <Problem text={err} />}{res && <><p className="font-medium">{res.message}</p><ul className="mt-2 space-y-1.5">{res.candidates.filter((c) => c.certainty >= 0.05).map((c) => <li key={c.food_id}><button onClick={() => onPick(c.food_id)} className="w-full flex items-center gap-3 rounded-lg border border-line px-2 py-1.5 hover:border-leaf text-left"><Thumb id={c.food_id} size={32} /><span className="flex-1 font-medium">{c.name}</span><span className="text-sm text-soft">{Math.round(c.certainty * 100)}% certain, seen in {c.region}</span></button></li>)}</ul><p className="text-sm text-soft mt-2">Raw model labels: {res.model_labels.map((l) => `${l.label} ${Math.round(l.probability * 100)}%`).join(', ')}</p></>}</div>
        </div>
      </div>
    </section>
  )
}

export default function Foods() {
  const { foods, byId, say } = useApp()
  const [params, setParams] = useSearchParams()
  const id = byId[params.get('food')] ? params.get('food') : 'avocado', food = byId[id]
  const [q, setQ] = useState(''), [group, setGroup] = useState('all'), [grams, setGrams] = useState(food.serving_g), [meal, setMeal] = useState('lunch'), [hits, setHits] = useState(null)
  useEffect(() => setGrams(byId[id].serving_g), [id, byId])
  const ok = grams > 0 && grams <= 3000
  const { data: a, error } = useLoad(() => api(`/nutrition/foods/${id}?grams=${ok ? grams : food.serving_g}`), [id, ok ? grams : 0])
  const pick = (f) => { setParams({ food: f }); window.scrollTo({ top: 0, behavior: 'smooth' }) }
  // the server also understands misspelled and local names, such as "ugali" or "bananna"
  useEffect(() => { if (q.trim().length < 3) { setHits(null); return } const t = setTimeout(() => api(`/foods/search?q=${encodeURIComponent(q)}`).then(setHits).catch(() => {}), 250); return () => clearTimeout(t) }, [q])
  const list = useMemo(() => {
    const s = q.trim().toLowerCase(), local = foods.filter((f) => f.name.toLowerCase().includes(s))
    const extra = s.length >= 3 && hits ? hits.matches.filter((m) => !local.some((l) => l.id === m.id)) : []
    return [...local, ...extra].filter((f) => group === 'all' || f.group === group)
  }, [foods, q, group, hits])
  const add = async () => { try { await post('/reports/meals', { day: localDay(), meal_type: meal, items: [{ food_id: id, grams: +grams }] }); say(`${food.name} (${grams} g) added to today's ${meal}`) } catch (e) { say(e.message, true) } }
  const m = Object.fromEntries((a?.nutrients ?? []).map((n) => [n.id, n]))
  return (
    <>
      <Title text="Turn a food around, change the amount, and see what it gives you.">Food explorer</Title>
      <div className="grid gap-5 lg:grid-cols-[1.05fr_1fr]">
        <section className="stage h-[340px] sm:h-[440px] lg:h-auto lg:min-h-[560px]">
          <Stage key="food" camera={{ position: [1.05, 1.15, 1.95], fov: 36 }} label={`3D model of ${food.name}`}>
            <FoodModel key={id} food={food} />
            <ContactShadows position={[0, -0.005, 0]} opacity={0.55} scale={3} blur={2.2} far={1.2} resolution={256} />
            <OrbitControls target={[0, 0.36, 0]} minDistance={1.1} maxDistance={4} maxPolarAngle={1.75} autoRotate autoRotateSpeed={1.4} enablePan={false} makeDefault />
          </Stage>
          <div className="absolute left-5 top-4 pointer-events-none"><h2 className="text-2xl font-bold">{food.name}</h2><p className="text-white/75">{GROUPS[food.group]}</p></div>
          <p className="absolute left-5 bottom-3 text-sm text-white/70 pointer-events-none">Drag to turn, scroll or pinch to zoom</p>
        </section>
        <section className="card">
          {error && <Problem text={error} />}
          <div className="grid grid-cols-2 gap-3 items-end"><div><label className="label" htmlFor="g">Amount in grams</label><input id="g" type="number" min="1" max="3000" className="field" value={grams} onChange={(e) => setGrams(e.target.value)} /></div><button className="btn-ghost text-sm" onClick={() => setGrams(food.serving_g)}>1 serving = {food.serving_g} g</button></div>
          <p className="text-sm text-soft mt-1.5">Serving: {food.serving_label}{!ok && <span className="text-tomato"> · enter 1 to 3000 g</span>}</p>
          {a && <>
            <dl className="grid grid-cols-5 gap-2 my-4 text-center">{[['kcal', 'kcal', ''], ['protein', 'Protein', 'g'], ['carbs', 'Carbs', 'g'], ['fat', 'Fat', 'g'], ['fiber', 'Fiber', 'g']].map(([k, l, u]) => <div key={k} className="rounded-xl bg-mist py-2.5 flex flex-col-reverse"><dt className="text-xs text-soft">{l}</dt><dd className="font-display font-bold text-lg tabular-nums">{m[k].reported ? fmt(m[k].amount) + u : '–'}</dd></div>)}</dl>
            <h3 className="font-bold mb-2">Vitamins and minerals <span className="font-normal text-sm text-soft">% of FDA Daily Value</span></h3>
            <ul className="grid sm:grid-cols-2 gap-x-6 gap-y-1.5 text-sm">{a.nutrients.filter((n) => n.kind !== 'macro' && !['fiber', 'protein', 'sugars'].includes(n.id)).map((n) => <li key={n.id} className="grid grid-cols-[1fr_auto_2.8rem] gap-2 border-b border-mist pb-1"><span>{n.name}</span><span className="text-soft tabular-nums">{n.reported ? `${fmt(n.amount)} ${n.unit}` : 'no data'}</span><b className={`text-right tabular-nums ${n.dv_percent >= 20 ? (n.kind === 'limit' ? 'text-tomato' : 'text-leafdk') : ''}`}>{n.reported && n.dv_percent != null ? n.dv_percent + '%' : ''}</b></li>)}</ul>
            <h3 className="font-bold mt-5 mb-2">What it offers <span className="font-normal text-sm text-soft">per serving</span></h3>
            {a.benefits.length ? <ul className="space-y-1.5 text-sm">{a.benefits.slice(0, 5).map((b) => <li key={b.nutrient}><b>{b.level === 'high' ? 'High in' : 'Source of'} {b.name.toLowerCase().replace('vitamin a', 'vitamin A').replace(/vitamin (\w+)/, (_, x) => 'vitamin ' + x.toUpperCase())}.</b> {b.text}</li>)}</ul> : <p className="text-sm text-soft">One serving gives less than 10% of the Daily Value of every tracked nutrient.</p>}
            {a.warnings.length > 0 && <ul className="mt-4 rounded-xl bg-mangolt p-3 text-sm space-y-1.5">{a.warnings.map((w) => <li key={w} className="flex gap-2"><TriangleAlert size={16} className="shrink-0 mt-0.5" aria-hidden />{w}</li>)}</ul>}
            <div className="flex flex-wrap gap-2 mt-4"><MealSelect value={meal} onChange={setMeal} /><button className="btn-main flex-1" disabled={!ok} onClick={add}><Plus size={18} aria-hidden />I ate this today</button></div>
            <p className="text-xs text-soft mt-3">{a.source.name}, item {a.source.ndb}: {a.source.description}</p>
          </>}
        </section>
      </div>
      <Photo onPick={pick} />
      <section className="mt-6">
        <div className="flex flex-wrap gap-3 mb-4"><div className="relative flex-1 min-w-60"><Search size={18} className="absolute left-3 top-1/2 -translate-y-1/2 text-soft" aria-hidden /><input className="field pl-10" aria-label="Search foods" placeholder="Search, also by local name or with a typing error" value={q} onChange={(e) => setQ(e.target.value)} /></div></div>
        <div className="flex flex-wrap gap-1.5 mb-4">{Object.entries(GROUPS).map(([k, l]) => <button key={k} onClick={() => setGroup(k)} aria-pressed={group === k} className={`chip ${group === k ? 'chip-on' : ''}`}>{l}</button>)}</div>
        {hits?.status === 'probable' && q.length >= 3 && <p className="mb-3 text-soft">“{q}” is not an exact name. Closest match is {Math.round(hits.certainty * 100)}% certain.</p>}
        <div className="grid grid-cols-[repeat(auto-fill,minmax(132px,1fr))] gap-3">{list.map((f) => <button key={f.id} onClick={() => pick(f.id)} aria-pressed={f.id === id} className={`bg-white rounded-2xl border p-3 text-left transition-colors ${f.id === id ? 'border-leaf ring-2 ring-leaf/25' : 'border-line hover:border-leaf'}`}><Thumb id={f.id} size={92} className="mx-auto" /><span className="block font-semibold text-sm mt-2 leading-tight">{f.name}</span><span className="text-sm text-soft">{f.kcal} kcal</span></button>)}</div>
        {!list.length && <div className="card text-soft">I do not know “{q}”, so I will not guess its nutrients.{hits?.suggestions?.length > 0 && <> Did you mean {hits.suggestions.map((s) => <button key={s.food_id} className="chip mx-1" onClick={() => pick(s.food_id)}>{s.name}</button>)}?</>}</div>}
      </section>
    </>
  )
}
