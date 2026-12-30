import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { Bot, Check, Refrigerator, RotateCcw, SkipForward } from 'lucide-react'
import { api, localDay, post, put } from '../api'
import { useApp, useLoad } from '../store'
import { Bar, FoodPicker, Loading, MACROS, Problem, Thumb, Title } from '../components/ui'

const STATUS = { planned: ['Planned', 'bg-mangolt text-ink'], eaten: ['Eaten', 'bg-leaflt text-leafdk'], skipped: ['Skipped', 'bg-mist text-soft'] }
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
      <section className="card mb-5">
        <div className="flex flex-wrap gap-x-6 gap-y-3 items-center">
          <label className="flex items-center gap-2 min-h-11 font-medium"><input type="checkbox" className="w-5 h-5 accent-leaf" checked={usePantry} onChange={(x) => setUse(x.target.checked)} /><Refrigerator size={18} aria-hidden />Only use foods I have at home</label>
          <label className="flex items-center gap-2 min-h-11 font-medium"><input type="checkbox" className="w-5 h-5 accent-leaf" checked={snack} onChange={(x) => setSnack(x.target.checked)} />Include a snack</label>
          <button className="btn-main ml-auto" disabled={busy || (usePantry && home.length < 3)} onClick={generate}>{busy ? 'Planning…' : plan ? 'Make a new plan' : 'Make my plan'}</button>
        </div>
        {usePantry && <div className="mt-4 border-t border-line pt-4"><FoodPicker label="Foods at home" value={home} onChange={setHome} />{home.length < 3 && <p className="text-sm text-soft mt-2">Choose at least 3 foods. Ten or more gives better plans.</p>}</div>}
      </section>
      {!plan ? <div className="card text-soft">No plan for today yet.</div> : <>
        <div className="grid gap-5 xl:grid-cols-[1fr_330px] items-start">
          <div className="grid gap-4 md:grid-cols-2">
            {plan.meals.map((m) => <section key={m.meal_type} className={`card ${m.status === 'skipped' ? 'opacity-60' : ''}`}>
              <div className="flex items-center gap-2 mb-3"><h2 className="text-xl font-bold capitalize">{m.meal_type}</h2><span className={`text-xs font-bold rounded-full px-2.5 py-1 ${STATUS[m.status][1]}`}>{STATUS[m.status][0]}</span><span className="ml-auto text-soft tabular-nums">{m.kcal} kcal</span></div>
              <ul className="space-y-1.5">{m.items.map((i) => <li key={i.food_id} className="flex items-center gap-3"><Thumb id={i.food_id} size={46} /><span className="flex-1"><span className="font-medium">{i.name}</span><span className="block text-sm text-soft">{i.grams} g, {Math.round(i.kcal)} kcal</span></span>{m.status === 'planned' && <button disabled={busy} title="Not available: replace it" aria-label={`${i.name} is not available, replace it`} className="w-11 h-11 grid place-items-center rounded-lg text-soft hover:bg-mist hover:text-ink" onClick={() => act(() => post(`/plans/${plan.id}/meals/${m.meal_type}/replan`, [i.food_id]), `${m.meal_type} planned again without ${i.name.toLowerCase()}`)}><RotateCcw size={17} /></button>}</li>)}</ul>
              {m.status !== 'eaten' && <div className="flex gap-2 mt-4">{m.status === 'planned' && <button className="btn-main flex-1" disabled={busy} onClick={() => act(() => post(`/plans/${plan.id}/meals/${m.meal_type}/confirm`), `${m.meal_type} recorded as eaten`)}><Check size={18} aria-hidden />I ate this</button>}<button className="btn-ghost" disabled={busy} onClick={() => act(() => post(`/plans/${plan.id}/meals/${m.meal_type}/skip`))}><SkipForward size={16} aria-hidden />{m.status === 'skipped' ? 'Undo skip' : 'Skip'}</button></div>}
            </section>)}
          </div>
          <section className="card"><h2 className="text-xl font-bold">Plan check</h2><p className="mt-1"><b className="font-display text-4xl">{e.score}</b><span className="text-soft">/100</span></p><p className="text-sm text-soft mb-4">Half for energy and macros ({e.macro_score}), half for vitamins and minerals ({e.micro_score}).</p>
            <div className="space-y-3"><Bar label="Energy" value={e.totals.kcal} target={plan.targets.kcal} unit="kcal" />{MACROS.map(([k, l, c]) => <Bar key={k} label={l} value={e.totals[k]} target={plan.targets[k]} unit="g" color={c} />)}</div>
            {e.low.length > 0 && <p className="text-sm mt-4 rounded-lg bg-mangolt p-3">Under 70% of target: {e.low.map((x) => x.replace('_', ' ')).join(', ')}.{e.low.includes('vitamin_d') && ' Few foods contain much vitamin D. Sunlight on the skin also provides it.'}{e.low.includes('vitamin_b12') && ' Vitamin B12 is found naturally in animal foods. If you eat none, ask a health professional about fortified foods or a supplement.'}</p>}
            {plan.trace.notes?.map((n) => <p key={n} className="text-sm mt-2 rounded-lg bg-mangolt p-3">{n}</p>)}
            <Link className="btn-ghost w-full mt-4" to={`/robot?foods=${[...new Set(plan.meals.filter((m) => m.status === 'planned').flatMap((m) => m.items.map((i) => i.food_id)))].slice(0, 5).join(',')}`}><Bot size={18} aria-hidden />Send the robot for these foods</Link>
          </section>
        </div>
        <section className="card mt-5"><h2 className="text-xl font-bold">Kitchen steps</h2><p className="text-soft text-sm mt-1 mb-4">Found by a STRIPS planner: every step's conditions are met by the steps before it.</p>
          <div className="grid gap-4 md:grid-cols-2 xl:grid-cols-4">{plan.actions.map((a) => <details key={a.meal} className="rounded-xl border border-line p-3"><summary className="cursor-pointer font-semibold capitalize min-h-8">{a.meal}: {a.steps.length} steps</summary><ol className="mt-2 list-decimal pl-5 text-sm space-y-0.5">{a.steps.map((s) => <li key={s.name}>{noun(s.name, byId)}</li>)}</ol><p className="text-xs text-soft mt-2">{a.valid ? 'Checked: ' : 'Problem: '}{a.check}. {a.expanded} states examined.</p></details>)}</div>
          {plan.trace.replans?.length > 0 && <div className="mt-4 text-sm"><h3 className="font-bold">Changes made to this plan</h3><ul className="mt-1 space-y-1">{plan.trace.replans.map((r, i) => <li key={i}><span className="capitalize">{r.meal}</span>: {r.missing.map((f) => byId[f].name).join(', ')} not available. New meal: {r.after.map((f) => byId[f].name.toLowerCase()).join(', ')}.</li>)}</ul></div>}
        </section></>}
    </>
  )
}
