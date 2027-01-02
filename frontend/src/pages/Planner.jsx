import { useEffect, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Link } from 'react-router-dom'
import { RotateCcw } from 'lucide-react'
import { Roll } from '../components/motion'
import { api, localDay, post, put } from '../api'
import { useApp, useLoad } from '../store'
import { Bar, FoodPicker, Loading, MACROS, Problem, Thumb, Title } from '../components/ui'

const STATUS = { planned: ['Planned', 'text-soft'], eaten: ['Eaten', 'text-leafdk font-semibold'], skipped: ['Skipped', 'text-soft'] }
const cap = (s) => s[0].toUpperCase() + s.slice(1)
const noun = (a, byId) => a.replace(/\((.*)\)/, (_, x) => ' ' + x.split(',').map((y) => byId[y]?.name.toLowerCase() ?? y).join(' for ')).replaceAll('_', ' ')

export default function Planner() {
  const { byId, say } = useApp()
  const day = localDay()
  const { data, error, reload, setData } = useLoad(async () => { const [plan, pantry] = await Promise.all([api(`/plans?day=${day}`), api('/me/pantry')]); return { plan, pantry } }, [day])
  const [usePantry, setUse] = useState(false), [snack, setSnack] = useState(true), [busy, setBusy] = useState(false), [home, setHome] = useState(null)
  useEffect(() => { if (data && home === null) setHome(data.pantry) }, [data, home])
  if (error) return <Problem text={error} retry={reload} />
  if (!data || home === null) return <Loading />
  const plan = data.plan
  const act = async (fn, msg) => { setBusy(true); try { const p = await fn(); setData({ ...data, plan: p }); if (msg) say(msg) } catch (e) { say(e.message, true) } finally { setBusy(false) } }
  const generate = () => act(async () => { if (usePantry) await put('/me/pantry', home); return post('/plans', { day, use_pantry: usePantry, snack }) }, 'New plan ready')
  const e = plan?.evaluation
  return (
    <>
      <Title text="The planner picks foods that fit your targets and diet, then works out the kitchen steps. A planned meal only counts after you confirm it.">Meal planner</Title>
      <section className="tool mb-12">
        <div className="flex flex-wrap gap-x-8 gap-y-3 items-center">
          <label className="flex items-center gap-2.5 min-h-11 font-medium"><input type="checkbox" className="size-5 accent-ink" checked={usePantry} onChange={(x) => setUse(x.target.checked)} />Only use foods I have at home</label>
          <label className="flex items-center gap-2.5 min-h-11 font-medium"><input type="checkbox" className="size-5 accent-ink" checked={snack} onChange={(x) => setSnack(x.target.checked)} />Include a snack</label>
          <button className="btn-main sm:ml-auto" disabled={busy || (usePantry && home.length < 3)} onClick={generate}>{busy ? 'Planning…' : plan ? 'Make a new plan' : 'Make my plan'}</button>
        </div>
        {usePantry && <div className="mt-4"><FoodPicker label="Foods at home" value={home} onChange={setHome} />{home.length < 3 && <p className="text-[.94rem] text-soft mt-2">Choose at least 3 foods. Ten or more gives better plans.</p>}</div>}
      </section>
      {!plan ? <p className="text-soft text-[1.06rem]">No plan for today yet.</p> : <>
        <div className="grid gap-x-14 gap-y-12 xl:grid-cols-[minmax(0,1fr)_320px] items-start">
          <div>
            {plan.meals.map((m) => <section key={m.meal_type} className={`card mb-11 transition-opacity duration-500 ${m.status === 'skipped' ? 'opacity-45' : ''}`}>
              <div className="bar-rule" /><div className="flex flex-wrap items-baseline gap-x-4 pt-3"><h2 className="capitalize text-[2rem]! font-extrabold!">{m.meal_type}</h2><span className={STATUS[m.status][1]}>{STATUS[m.status][0]}</span><b className="ml-auto tabular-nums">{m.kcal} kcal</b></div>
              <ul className="grid grid-cols-2 sm:grid-cols-4 gap-x-4 gap-y-5 mt-3"><AnimatePresence mode="popLayout" initial={false}>{m.items.map((i) => <motion.li layout key={i.food_id} initial={{ opacity: 0, y: -46, rotate: -5 }} animate={{ opacity: 1, y: 0, rotate: 0 }} exit={{ opacity: 0, x: -50, rotate: -8, transition: { duration: 0.22 } }} transition={{ type: 'spring', stiffness: 320, damping: 21 }} className="relative min-w-0"><Thumb id={i.food_id} size={200} className="w-full! h-auto! max-w-44" /><b className="block mt-1 leading-tight">{i.name}</b><span className="text-[.95rem] text-soft">{i.grams} g, {Math.round(i.kcal)} kcal</span>{m.status === 'planned' && <button disabled={busy} title="Not available: replace it" aria-label={`${i.name} is not available, replace it`} className="absolute right-0 top-0 size-10 grid place-items-center rounded-full bg-white/80 hover:bg-ink hover:text-white transition-colors [&>svg]:transition-transform [&>svg]:duration-500 hover:[&>svg]:-rotate-180" onClick={() => act(() => post(`/plans/${plan.id}/meals/${m.meal_type}/replan`, [i.food_id]), `${m.meal_type} planned again without ${i.name.toLowerCase()}`)}><RotateCcw size={17} /></button>}</motion.li>)}</AnimatePresence></ul>
              {m.status !== 'eaten' && <div className="flex gap-2 mt-6">{m.status === 'planned' && <button className="btn-main" disabled={busy} onClick={() => act(() => post(`/plans/${plan.id}/meals/${m.meal_type}/confirm`), `${m.meal_type} recorded as eaten`)}>I ate this</button>}<button className="btn-ghost" disabled={busy} onClick={() => act(() => post(`/plans/${plan.id}/meals/${m.meal_type}/skip`))}>{m.status === 'skipped' ? 'Undo skip' : 'Skip'}</button></div>}
            </section>)}
          </div>
          <section className="xl:sticky xl:top-12"><h2 className="text-[1.7rem]! font-extrabold!">Plan check</h2><p className="mt-3 leading-none"><b className="font-black text-[5.6rem] tracking-[-.06em] leading-[.8]"><Roll value={e.score} from={0} /></b><span className="text-soft text-lg ml-1.5">of 100</span></p><p className="text-soft text-[.94rem] mt-2 mb-6">Half for energy and macros ({e.macro_score}), half for vitamins and minerals ({e.micro_score}).</p>
            <div className="space-y-4"><Bar label="Energy" value={e.totals.kcal} target={plan.targets.kcal} unit="kcal" />{MACROS.map(([k, l, c]) => <Bar key={k} label={l} value={e.totals[k]} target={plan.targets[k]} unit="g" color={c} />)}</div>
            {e.low.length > 0 && <p className="note mt-6 text-[.94rem]">Under 70% of target: {e.low.map((x) => x.replace('_', ' ')).join(', ')}.{e.low.includes('vitamin_d') && ' Few foods contain much vitamin D. Sunlight on the skin also provides it.'}{e.low.includes('vitamin_b12') && ' Vitamin B12 is found naturally in animal foods. If you eat none, ask a health professional about fortified foods or a supplement.'}</p>}
            {plan.trace.notes?.map((n) => <p key={n} className="note mt-2 text-[.94rem]">{n}</p>)}
            <Link className="btn-ghost w-full mt-6" to={`/robot?foods=${[...new Set(plan.meals.filter((m) => m.status === 'planned').flatMap((m) => m.items.map((i) => i.food_id)))].slice(0, 5).join(',')}`}>Send the robot for these foods</Link>
          </section>
        </div>
        <section className="mt-20"><h2 className="text-[2rem]! font-extrabold!">Kitchen steps</h2><p className="text-soft mt-1.5 mb-6">Found by a STRIPS planner: every step's conditions are met by the steps before it.</p>
          <div className="grid gap-x-10 gap-y-9 md:grid-cols-2 xl:grid-cols-4">{plan.actions.map((a) => <div key={a.meal} className="border-t-[1.5px] border-ink pt-3"><h3>{cap(a.meal)}: {a.steps.length} steps</h3><ol className="mt-2.5 list-decimal pl-5 text-[.94rem] space-y-1 marker:text-soft">{a.steps.map((s) => <li key={s.name}>{noun(s.name, byId)}</li>)}</ol><p className="text-[.88rem] text-soft mt-3">{a.valid ? 'Checked: ' : 'Problem: '}{a.check}. {a.expanded} states examined.</p></div>)}</div>
          {plan.trace.replans?.length > 0 && <div className="mt-9"><h3>Changes made to this plan</h3><ul className="mt-2 space-y-1.5">{plan.trace.replans.map((r, i) => <li key={i}><span className="capitalize">{r.meal}</span>: {r.missing.map((f) => byId[f].name).join(', ')} not available. New meal: {r.after.map((f) => byId[f].name.toLowerCase()).join(', ')}.</li>)}</ul></div>}
        </section></>}
    </>
  )
}
