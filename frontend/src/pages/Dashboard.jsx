import { useState } from 'react'
import { Link } from 'react-router-dom'
import { ChevronLeft, ChevronRight } from 'lucide-react'
import { api, localDay, niceDay, shiftDay } from '../api'
import { useApp, useLoad } from '../store'
import { Energy, Facts, fmt, Loading, part, Problem, Thumb, Title } from '../components/ui'
import Recs from '../components/Recs'

// the day written as a food label: name, key, unit, indented
const MAIN = [['Total fat', 'fat', 'g'], ['Saturated fat', 'sat_fat', 'g', 1], ['Sodium', 'sodium', 'mg'], ['Total carbohydrate', 'carbs', 'g'], ['Fiber', 'fiber', 'g', 1], ['Protein', 'protein', 'g']]
const MINOR = [['Vitamin D', 'vitamin_d', 'µg'], ['Calcium', 'calcium', 'mg'], ['Iron', 'iron', 'mg'], ['Potassium', 'potassium', 'mg'], ['Magnesium', 'magnesium', 'mg'], ['Zinc', 'zinc', 'mg'], ['Vitamin A', 'vitamin_a', 'µg'], ['Vitamin C', 'vitamin_c', 'mg'], ['Vitamin B12', 'vitamin_b12', 'µg'], ['Folate', 'folate', 'µg']]
const LIMIT = ['sodium', 'sat_fat']

export function DaySwitch({ day, setDay }) {
  const today = localDay(), b = 'size-11 grid place-items-center rounded-full hover:bg-ink hover:text-white transition-colors disabled:opacity-25 disabled:hover:bg-transparent disabled:hover:text-ink'
  return <div className="flex items-center"><button aria-label="Previous day" className={b} onClick={() => setDay(shiftDay(day, -1))}><ChevronLeft size={20} /></button><span className="font-bold min-w-30 text-center">{day === today ? 'Today' : niceDay(day)}</span><button aria-label="Next day" disabled={day >= today} className={b} onClick={() => setDay(shiftDay(day, 1))}><ChevronRight size={20} /></button></div>
}

export default function Dashboard() {
  const { me } = useApp()
  const [day, setDay] = useState(localDay())
  const { data, error, reload } = useLoad(async () => { const [d, r] = await Promise.all([api(`/reports/daily?day=${day}`), api(`/recommendations?day=${day}`)]); return { d, r } }, [day])
  if (error) return <Problem text={error} retry={reload} />
  if (!data) return <Loading />
  const { d, r } = data, t = d.totals, g = d.targets
  const row = ([name, k, u, sub]) => ({ name, amount: t[k], unit: u, pct: part(t[k], g[k]), sub, strong: !sub && !k.startsWith('vitamin') && MAIN.some((m) => m[1] === k), bad: LIMIT.includes(k) && t[k] > g[k] })
  return (
    <>
      <Title right={<DaySwitch day={day} setDay={setDay} />} text={d.meals.length ? undefined : 'Nothing is recorded for this day yet. Record a meal to see your numbers fill in.'}>Hello, {me.name.split(' ')[0]}</Title>
      {!d.personal && <p className="note mb-8">These are general 2,000 kcal targets. <Link to="/profile" className="link text-ink!">Add your age, sex, height and weight</Link> to get your own.</p>}
      <Energy totals={t} targets={g}>{d.kcal_range && <p className="text-soft mt-3">Estimated {d.kcal_range[0].toLocaleString('en')} to {d.kcal_range[1].toLocaleString('en')} kcal, because {d.estimated_items} amount{d.estimated_items > 1 ? 's were' : ' was'} assumed.</p>}</Energy>
      <div className="grid gap-x-16 gap-y-14 xl:grid-cols-[minmax(0,1fr)_330px] items-start mt-16">
        <div className="space-y-16 min-w-0">
          <section>
            <div className="flex items-baseline justify-between mb-5"><h2 className="text-[2rem]! font-extrabold!">Meals eaten</h2><Link to="/tracker" className="link">Add a meal</Link></div>
            {d.meals.length ? <ul>{d.meals.map((m) => <li key={m.id} className="grid sm:grid-cols-[8rem_minmax(0,1fr)] gap-x-4 gap-y-1 border-t-[1.5px] border-ink py-4"><p><b className="capitalize text-[1.15rem]">{m.meal_type}</b><span className="block text-soft num">{m.kcal} kcal</span></p><div><div className="flex flex-wrap -ml-2">{m.items.map((i, k) => <span key={i.id} className="drop" style={{ animationDelay: `${k * 0.07}s` }}><Thumb id={i.food_id} size={104} /></span>)}</div><p className="text-soft text-[.95rem] mt-1">{m.items.map((i) => `${i.name} ${i.estimated ? '~' : ''}${Math.round(i.grams)} g`).join(', ')}</p></div></li>)}</ul>
              : <p className="text-soft">No meals yet. You can also <Link to="/assistant" className="link">tell the assistant what you ate</Link> in your own words.</p>}
          </section>
          <section><h2 className="text-[2rem]! font-extrabold!">Good next choices</h2><p className="text-soft mt-1.5 mb-7">{r.basis === 'none' ? 'Based on your goal.' : `Based on your goal and your intake (${r.basis}).`} Found by the expert system.</p><Recs items={r.items.slice(0, 4)} /></section>
        </div>
        <Facts className="max-w-sm" title="Nutrition so far" top={<p className="flex justify-between font-bold"><span>{day === localDay() ? 'Today' : niceDay(day)}</span><span>{d.meals.length} meal{d.meals.length === 1 ? '' : 's'}</span></p>} small="Eaten on this day" kcal={t.kcal} head="% of your target" rows={MAIN.map(row)} minor={MINOR.map(row)} note="Keep sodium and saturated fat below 100%. For everything else, 100% is the aim." />
      </div>
    </>
  )
}
