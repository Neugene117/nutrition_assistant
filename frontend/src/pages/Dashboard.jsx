import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ChevronLeft, ChevronRight, MessageCircle, Plus } from 'lucide-react'
import { api, localDay, niceDay, shiftDay } from '../api'
import { useApp, useLoad } from '../store'
import { Bar, Loading, MACROS, Problem, Ring, Thumb, Title } from '../components/ui'
import Recs from '../components/Recs'

const MICROS = [['calcium', 'Calcium', 'mg'], ['iron', 'Iron', 'mg'], ['magnesium', 'Magnesium', 'mg'], ['potassium', 'Potassium', 'mg'], ['zinc', 'Zinc', 'mg'], ['vitamin_a', 'Vitamin A', 'µg'], ['vitamin_c', 'Vitamin C', 'mg'], ['vitamin_d', 'Vitamin D', 'µg'], ['vitamin_b12', 'Vitamin B12', 'µg'], ['folate', 'Folate', 'µg']]
const LIMITS = [['sodium', 'Sodium', 'mg'], ['sat_fat', 'Saturated fat', 'g']]

export function DaySwitch({ day, setDay }) {
  const today = localDay()
  return <div className="flex items-center gap-1 bg-white border border-line rounded-xl"><button aria-label="Previous day" className="w-11 h-11 grid place-items-center" onClick={() => setDay(shiftDay(day, -1))}><ChevronLeft size={18} /></button><span className="font-semibold min-w-28 text-center">{day === today ? 'Today' : niceDay(day)}</span><button aria-label="Next day" disabled={day >= today} className="w-11 h-11 grid place-items-center disabled:opacity-30" onClick={() => setDay(shiftDay(day, 1))}><ChevronRight size={18} /></button></div>
}

export default function Dashboard() {
  const { me } = useApp()
  const [day, setDay] = useState(localDay())
  const { data, error, reload } = useLoad(async () => { const [d, r] = await Promise.all([api(`/reports/daily?day=${day}`), api(`/recommendations?day=${day}`)]); return { d, r } }, [day])
  if (error) return <Problem text={error} retry={reload} />
  if (!data) return <Loading />
  const { d, r } = data, t = d.totals, g = d.targets
  return (
    <>
      <Title right={<DaySwitch day={day} setDay={setDay} />} text={d.meals.length ? undefined : 'Nothing is recorded for this day yet. Record a meal to see your numbers fill in.'}>Hello, {me.name.split(' ')[0]}</Title>
      {!d.personal && <div className="mb-5 rounded-xl bg-mangolt px-4 py-3 flex flex-wrap items-center gap-3"><span className="flex-1 min-w-60">These are general 2,000 kcal targets. Add your age, sex, height and weight for personal ones.</span><Link to="/profile" className="btn-ghost">Complete profile</Link></div>}
      <div className="grid gap-5 xl:grid-cols-3 items-start">
        <section className="card xl:col-span-2 grid sm:grid-cols-[auto_1fr] gap-6 items-center">
          <div className="text-center"><Ring value={t.kcal} target={g.kcal} />{d.kcal_range && <p className="text-sm text-soft mt-1 max-w-48">Estimated {d.kcal_range[0].toLocaleString('en')} to {d.kcal_range[1].toLocaleString('en')} kcal, because {d.estimated_items} amount{d.estimated_items > 1 ? 's were' : ' was'} assumed</p>}</div>
          <div className="space-y-4">{MACROS.map(([k, l, c]) => <Bar key={k} label={l} value={t[k]} target={g[k]} unit="g" color={c} />)}</div>
        </section>
        <section className="card">
          <div className="flex items-center justify-between mb-3"><h2 className="text-xl font-bold">Meals eaten</h2><Link to="/tracker" className="font-semibold text-leafdk inline-flex items-center gap-1 min-h-11"><Plus size={16} aria-hidden />Add</Link></div>
          {d.meals.length ? <ul className="space-y-3">{d.meals.map((m) => <li key={m.id}><div className="flex justify-between"><b className="capitalize">{m.meal_type}</b><span className="text-soft tabular-nums">{m.kcal} kcal</span></div><div className="flex flex-wrap items-center gap-1 mt-1">{m.items.map((i) => <span key={i.id} title={`${i.name}, ${i.grams} g`}><Thumb id={i.food_id} size={38} /></span>)}<span className="text-sm text-soft basis-full">{m.items.map((i) => `${i.name} ${i.estimated ? '~' : ''}${Math.round(i.grams)} g`).join(', ')}</span></div></li>)}</ul>
            : <div className="text-soft"><p>No meals yet. You can type one in your own words:</p><Link to="/assistant" className="btn-ghost mt-3"><MessageCircle size={17} aria-hidden />Tell the assistant</Link></div>}
        </section>
        <section className="card xl:col-span-2"><h2 className="text-xl font-bold mb-4">Vitamins and minerals</h2>
          <div className="grid sm:grid-cols-2 gap-x-8 gap-y-3.5">{MICROS.map(([k, l, u]) => <Bar key={k} label={l} value={t[k]} target={g[k]} unit={u} />)}</div>
          <h3 className="font-bold mt-6 mb-3">Keep below the limit</h3><div className="grid sm:grid-cols-2 gap-x-8 gap-y-3.5">{LIMITS.map(([k, l, u]) => <Bar key={k} label={l} value={t[k]} target={g[k]} unit={u} color="var(--color-mango)" limit />)}</div>
        </section>
        <section className="card"><h2 className="text-xl font-bold">Good next choices</h2><p className="text-sm text-soft mt-1 mb-3">{r.basis === 'none' ? 'Based on your goal.' : `Based on your goal and your intake (${r.basis}).`} Found by the expert system.</p><Recs items={r.items.slice(0, 4)} /></section>
      </div>
    </>
  )
}
