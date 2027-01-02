import { useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Trash2 } from 'lucide-react'
import { api, del, localDay, niceDay, post } from '../api'
import { useApp, useLoad } from '../store'
import { fmt, FoodPicker, Loading, part, Problem, Thumb, Title } from '../components/ui'
import { OUT } from '../components/motion'
import { DaySwitch } from './Dashboard'

export const MealSelect = ({ value, onChange, id }) => <select id={id} aria-label="Meal" className="field w-auto!" value={value} onChange={(e) => onChange(e.target.value)}>{['breakfast', 'lunch', 'dinner', 'snack'].map((m) => <option key={m} value={m}>{m[0].toUpperCase() + m.slice(1)}</option>)}</select>
const METRICS = [['kcal', 'Energy', 'kcal', 'var(--color-ink)'], ['protein', 'Protein', 'g', 'var(--color-protein)'], ['carbs', 'Carbohydrates', 'g', 'var(--color-carbs)'], ['fat', 'Fat', 'g', 'var(--color-fat)'], ['fiber', 'Fiber', 'g', 'var(--color-fiber)'], ['iron', 'Iron', 'mg', 'var(--color-ink)'], ['calcium', 'Calcium', 'mg', 'var(--color-ink)']]

/** One nutrient over seven days against the target, with the same numbers in a table. */
function Week({ w }) {
  const [k, setK] = useState('kcal'), [tip, setTip] = useState(null)
  const [, label, unit, color] = METRICS.find((m) => m[0] === k), t = w.targets[k]
  const max = Math.max(t * 1.15, ...w.days.map((d) => d.totals[k])) || 1, H = 200, top = 26, y = (v) => top + H - (v / max) * H
  return (
    <section className="mt-20"><h2 className="text-[2rem]! font-extrabold!">Last 7 days</h2><p className="text-soft mt-1.5">{w.recorded_days ? `Average on ${w.recorded_days} recorded day${w.recorded_days > 1 ? 's' : ''}: ${fmt(w.average[k])} ${unit}, ${w.percent[k]}% of target` : 'No meals recorded this week.'}</p>
      <div className="tabs mt-5">{METRICS.map(([m, l]) => <button key={m} aria-pressed={k === m} onClick={() => setK(m)} className={`tab ${k === m ? 'tab-on' : ''}`}>{l}</button>)}</div>
      <div className="relative mt-6" onMouseLeave={() => setTip(null)}>
        <svg viewBox="0 0 700 262" className="w-full" role="img" aria-label={`${label} per day: ${w.days.map((d) => `${niceDay(d.day)} ${fmt(d.totals[k])}`).join(', ')}`}>
          <line x1="0" x2="700" y1={top + H} y2={top + H} stroke="var(--color-ink)" strokeWidth="2" />
          {w.days.map((d, i) => { const v = d.totals[k], x = i * 100 + 36, h = Math.max(top + H - y(v), 0); return <g key={d.day} onMouseEnter={() => setTip(i)}><rect x={i * 100} y="0" width="100" height="262" fill={tip === i ? 'var(--color-haze)' : 'transparent'} /><motion.rect x={x - 6} width="40" fill={color} initial={{ height: 0, y: top + H }} animate={{ height: h, y: top + H - h }} transition={{ duration: 0.8, ease: OUT, delay: i * 0.045 }} />{v > 0 && <text x={x + 14} y={y(v) - 8} textAnchor="middle" fontSize="14" fontWeight="700" fill="var(--color-ink)">{fmt(v)}</text>}<text x={x + 14} y={top + H + 24} textAnchor="middle" fontSize="13" fill="var(--color-soft)">{niceDay(d.day)}</text></g> })}
          <line x1="0" x2="700" y1={y(t)} y2={y(t)} stroke="var(--color-ink)" strokeWidth="1.5" strokeDasharray="1 5" strokeLinecap="round" /><text x="0" y={y(t) - 7} fontSize="13" fontWeight="600" fill="var(--color-ink)">Target {fmt(t)} {unit}</text>
        </svg>
        {tip != null && <p className="absolute top-0 -translate-x-1/2 bg-ink text-white text-sm px-3 py-2 pointer-events-none whitespace-nowrap max-sm:hidden" style={{ left: `${Math.min(88, Math.max(12, (tip * 100 + 50) / 7))}%` }}>{niceDay(w.days[tip].day)}: {fmt(w.days[tip].totals[k])} {unit}, {part(w.days[tip].totals[k], t)}% of target</p>}
      </div>
      <details className="mt-3"><summary className="link min-h-9 inline-flex items-center">Show all numbers</summary>
        <div className="overflow-x-auto mt-2"><table className="w-full min-w-[620px] text-[.94rem] tabular-nums [&_td]:py-2 [&_th]:py-2 [&_td]:text-right [&_th]:text-right [&_th:first-child]:text-left"><thead><tr><th className="font-semibold">Day</th>{METRICS.map(([m, l, u]) => <th key={m} className="font-semibold">{l}, {u}</th>)}</tr></thead><tbody>{w.days.map((d) => <tr key={d.day} className="border-t border-line"><th className="font-normal">{niceDay(d.day)}</th>{METRICS.map(([m]) => <td key={m}>{fmt(d.totals[m])}</td>)}</tr>)}</tbody></table></div></details>
    </section>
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
      <div className="grid gap-x-14 gap-y-12 lg:grid-cols-[minmax(0,1fr)_minmax(0,1.1fr)] items-start">
        <section className="tool"><h2 className="mb-4 text-[1.7rem]! font-extrabold!">Add a meal</h2><MealSelect value={meal} onChange={setMeal} /><div className="mt-5"><FoodPicker value={picked} onChange={setPicked} max={12} height="max-h-60" /></div>
          {picked.length > 0 && <ul className="mt-5 space-y-2">{picked.map((f) => <li key={f} className="flex flex-wrap items-center gap-x-2.5 gap-y-1"><Thumb id={f} size={44} /><span className="flex-1 min-w-28 font-semibold leading-tight">{byId[f].name}</span><input type="number" min="1" max="3000" aria-label={`Grams of ${byId[f].name}`} disabled={amt[f] === '?'} className="field w-22! tabular-nums disabled:bg-haze!" value={amt[f] === '?' ? '' : amt[f] ?? byId[f].serving_g} onChange={(e) => setAmt({ ...amt, [f]: e.target.value })} /><span>g</span><label className="flex items-center gap-2 min-h-11"><input type="checkbox" className="size-4.5 accent-ink" checked={amt[f] === '?'} onChange={(e) => { const n = { ...amt }; if (e.target.checked) n[f] = '?'; else delete n[f]; setAmt(n) }} />not sure</label></li>)}</ul>}
          <button className="btn-main w-full mt-5" disabled={!picked.length || busy || bad} onClick={save}>{busy ? 'Saving…' : 'Record this meal'}</button>{bad && <p className="text-tomato mt-2">Amounts must be between 1 and 3000 g.</p>}
        </section>
        <section><h2 className="mb-5 text-[1.7rem]! font-extrabold!">Meals on this day</h2>
          {!data ? <Loading /> : data.d.meals.length === 0 ? <p className="text-soft">No meals recorded for this day.</p> : <ul><AnimatePresence initial={false}>{data.d.meals.map((m) => <motion.li layout key={m.id} initial={{ opacity: 0, height: 0 }} animate={{ opacity: 1, height: 'auto' }} exit={{ opacity: 0, height: 0 }} transition={{ duration: 0.5, ease: OUT }} className="overflow-hidden"><div className="flex items-center gap-x-3 border-t-[1.5px] border-ink pt-1"><h3 className="capitalize text-[1.15rem]!">{m.meal_type}</h3><span className="text-soft">{{ plan: 'from your plan', chat: 'from the chat', manual: '' }[m.source]}</span><b className="ml-auto tabular-nums">{m.kcal} kcal</b><button aria-label={`Delete ${m.meal_type}`} className="size-11 -mr-3 grid place-items-center text-soft hover:text-tomato transition-colors" onClick={async () => { try { await del(`/reports/meals/${m.id}`); say('Meal deleted'); reload() } catch (e) { say(e.message, true) } }}><Trash2 size={17} /></button></div>
            <ul className="mb-7 divide-y divide-line">{m.items.map((i) => <li key={i.id} className="flex items-center gap-3.5 py-1"><Thumb id={i.food_id} size={72} /><span className="flex-1 font-medium leading-tight">{i.name}<span className="block text-[.88rem] font-normal text-soft">Protein {fmt(i.protein)} g, carbs {fmt(i.carbs)} g, fat {fmt(i.fat)} g</span></span><span className="tabular-nums whitespace-nowrap">{i.estimated ? 'about ' : ''}{Math.round(i.grams)} g</span></li>)}</ul></motion.li>)}</AnimatePresence></ul>}
        </section>
      </div>
      {data && <Week w={data.w} />}
    </>
  )
}
