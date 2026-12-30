import { useState } from 'react'
import { Trash2 } from 'lucide-react'
import { api, del, localDay, niceDay, post } from '../api'
import { useApp, useLoad } from '../store'
import { fmt, FoodPicker, Loading, Problem, Thumb, Title } from '../components/ui'
import { DaySwitch } from './Dashboard'

export const MealSelect = ({ value, onChange, id }) => <select id={id} aria-label="Meal" className="field w-auto!" value={value} onChange={(e) => onChange(e.target.value)}>{['breakfast', 'lunch', 'dinner', 'snack'].map((m) => <option key={m} value={m}>{m[0].toUpperCase() + m.slice(1)}</option>)}</select>
const METRICS = [['kcal', 'Energy', 'kcal', 'var(--color-leaf)'], ['protein', 'Protein', 'g', 'var(--color-protein)'], ['carbs', 'Carbohydrates', 'g', 'var(--color-carbs)'], ['fat', 'Fat', 'g', 'var(--color-fat)'], ['fiber', 'Fiber', 'g', 'var(--color-fiber)'], ['iron', 'Iron', 'mg', 'var(--color-leaf)'], ['calcium', 'Calcium', 'mg', 'var(--color-leaf)']]

function Week({ w }) {
  const [k, setK] = useState('kcal')
  const [, label, unit, color] = METRICS.find((m) => m[0] === k), t = w.targets[k]
  const max = Math.max(t * 1.15, ...w.days.map((d) => d.totals[k])) || 1, H = 190, y = (v) => H - (v / max) * H
  return (
    <section className="card mt-5"><div className="flex flex-wrap justify-between gap-3 mb-4"><div><h2 className="text-xl font-bold">Last 7 days</h2><p className="text-soft text-sm">{w.recorded_days ? `Average on ${w.recorded_days} recorded day${w.recorded_days > 1 ? 's' : ''}: ${fmt(w.average[k])} ${unit}, ${w.percent[k]}% of target` : 'No meals recorded this week.'}</p></div>
      <div className="flex flex-wrap gap-1.5">{METRICS.map(([m, l]) => <button key={m} aria-pressed={k === m} onClick={() => setK(m)} className={`chip ${k === m ? 'chip-on' : ''}`}>{l}</button>)}</div></div>
      <svg viewBox="0 0 700 250" className="w-full" role="img" aria-label={`${label} per day: ${w.days.map((d) => `${niceDay(d.day)} ${fmt(d.totals[k])}`).join(', ')}`}>
        <line x1="0" x2="700" y1={H + 20} y2={H + 20} stroke="var(--color-line)" />
        {w.days.map((d, i) => { const v = d.totals[k], x = i * 100 + 22; return <g key={d.day}><rect x={x} width="56" y={y(v) + 20} height={Math.max(H - y(v), 0)} rx="5" fill={color} style={{ transition: 'all .5s' }} />{v > 0 && <text x={x + 28} y={y(v) + 13} textAnchor="middle" fontSize="14" fontWeight="600" fill="var(--color-ink)">{fmt(v)}</text>}<text x={x + 28} y={H + 42} textAnchor="middle" fontSize="13" fill="var(--color-soft)">{niceDay(d.day)}</text></g> })}
        <line x1="0" x2="700" y1={y(t) + 20} y2={y(t) + 20} stroke="var(--color-ink)" strokeDasharray="6 5" /><text x="698" y={y(t) + 13} textAnchor="end" fontSize="13" fontWeight="600" fill="var(--color-ink)">target {fmt(t)} {unit}</text>
      </svg></section>
  )
}

export default function Tracker() {
  const { byId, say } = useApp()
  const [day, setDay] = useState(localDay()), [meal, setMeal] = useState('lunch'), [picked, setPicked] = useState([]), [amt, setAmt] = useState({}), [busy, setBusy] = useState(false)
  const { data, error, reload } = useLoad(async () => { const [d, w] = await Promise.all([api(`/reports/daily?day=${day}`), api(`/reports/weekly?end=${day}`)]); return { d, w } }, [day])
  const bad = picked.some((f) => amt[f] !== undefined && amt[f] !== '?' && !(amt[f] > 0 && amt[f] <= 3000))
  const save = async () => { setBusy(true); try { await post('/reports/meals', { day, meal_type: meal, items: picked.map((f) => ({ food_id: f, grams: amt[f] === '?' ? null : +(amt[f] ?? byId[f].serving_g) })) }); setPicked([]); setAmt({}); say('Meal recorded'); reload() } catch (e) { say(e.message, true) } finally { setBusy(false) } }
  if (error) return <Problem text={error} retry={reload} />
  return (
    <>
      <Title text="Record what you really ate. Planned meals appear here only after you confirm them." right={<DaySwitch day={day} setDay={setDay} />}>Meal tracker</Title>
      <div className="grid gap-5 lg:grid-cols-2 items-start">
        <section className="card"><h2 className="text-xl font-bold mb-3">Add a meal</h2><MealSelect value={meal} onChange={setMeal} /><div className="mt-4"><FoodPicker value={picked} onChange={setPicked} max={12} height="max-h-52" /></div>
          {picked.length > 0 && <ul className="mt-4 space-y-2 border-t border-line pt-4">{picked.map((f) => <li key={f} className="flex flex-wrap items-center gap-2"><Thumb id={f} size={36} /><span className="flex-1 min-w-28 font-medium">{byId[f].name}</span><input type="number" min="1" max="3000" aria-label={`Grams of ${byId[f].name}`} disabled={amt[f] === '?'} className="field w-24! disabled:bg-mist" value={amt[f] === '?' ? '' : amt[f] ?? byId[f].serving_g} onChange={(e) => setAmt({ ...amt, [f]: e.target.value })} /><span className="text-soft">g</span><label className="flex items-center gap-1.5 text-sm min-h-11"><input type="checkbox" className="w-4.5 h-4.5 accent-leaf" checked={amt[f] === '?'} onChange={(e) => { const n = { ...amt }; if (e.target.checked) n[f] = '?'; else delete n[f]; setAmt(n) }} />not sure</label></li>)}</ul>}
          <button className="btn-main w-full mt-4" disabled={!picked.length || busy || bad} onClick={save}>{busy ? 'Saving…' : 'Record this meal'}</button>{bad && <p className="text-tomato text-sm mt-2">Amounts must be between 1 and 3000 g.</p>}
        </section>
        <section className="card"><h2 className="text-xl font-bold mb-3">Meals on this day</h2>
          {!data ? <Loading /> : data.d.meals.length === 0 ? <p className="text-soft">No meals recorded for this day.</p> : <ul className="space-y-4">{data.d.meals.map((m) => <li key={m.id} className="border-b border-line pb-3 last:border-0"><div className="flex items-center"><b className="capitalize">{m.meal_type}</b><span className="text-sm text-soft ml-2">{{ plan: 'from your plan', chat: 'from the chat', manual: '' }[m.source]}</span><span className="ml-auto tabular-nums">{m.kcal} kcal</span><button aria-label={`Delete ${m.meal_type}`} className="w-11 h-11 grid place-items-center text-soft hover:text-tomato" onClick={async () => { try { await del(`/reports/meals/${m.id}`); say('Meal deleted'); reload() } catch (e) { say(e.message, true) } }}><Trash2 size={17} /></button></div>
            <ul className="text-sm space-y-1">{m.items.map((i) => <li key={i.id} className="flex items-center gap-2"><Thumb id={i.food_id} size={30} /><span className="flex-1">{i.name}</span><span className="text-soft tabular-nums">{i.estimated ? 'about ' : ''}{Math.round(i.grams)} g, P {fmt(i.protein)} C {fmt(i.carbs)} F {fmt(i.fat)}</span></li>)}</ul></li>)}</ul>}
        </section>
      </div>
      {data && <Week w={data.w} />}
    </>
  )
}
