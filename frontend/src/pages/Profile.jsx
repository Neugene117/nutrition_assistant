import { useState } from 'react'
import { put } from '../api'
import { useApp } from '../store'
import { fmt, FoodPicker, Title } from '../components/ui'

const LABEL = { sedentary: 'Mostly sitting', light: 'Light exercise 1 to 3 days a week', moderate: 'Moderate exercise 3 to 5 days a week', active: 'Hard exercise 6 to 7 days a week', none: 'No restriction', pescatarian: 'Pescatarian', vegetarian: 'Vegetarian', vegan: 'Vegan', dairy: 'Milk', egg: 'Egg', fish: 'Fish', shellfish: 'Shellfish', nuts: 'Nuts and peanuts', soy: 'Soy', gluten: 'Gluten (wheat)' }
const NUM = ['age', 'height_cm', 'weight_kg']

export default function Profile() {
  const { me, setMe, say } = useApp()
  const [p, setP] = useState({ name: me.name, ...me.profile }), [busy, setBusy] = useState(false)
  const set = (k, v) => setP({ ...p, [k]: v }), o = me.options, r = me.requirements
  const save = async (e) => { e.preventDefault(); setBusy(true); try { const b = { ...p }; NUM.forEach((k) => { b[k] = b[k] === '' || b[k] == null ? null : +b[k] }); b.sex = b.sex || null; setMe(await put('/me/profile', b)); say('Profile saved') } catch (x) { say(x.message, true) } finally { setBusy(false) } }
  const num = (k, l, a, b, step) => <div><label className="label" htmlFor={k}>{l}</label><input id={k} type="number" min={a} max={b} step={step} className="field" value={p[k] ?? ''} onChange={(e) => set(k, e.target.value)} /></div>
  const sel = (k, l, opts) => <div><label className="label" htmlFor={k}>{l}</label><select id={k} className="field" value={p[k] ?? ''} onChange={(e) => set(k, e.target.value)}>{opts.map(([v, t]) => <option key={v} value={v}>{t}</option>)}</select></div>
  return (
    <>
      <Title text="Used to calculate your daily targets and to keep unsuitable foods out of every suggestion. For adults aged 18 and over.">Profile</Title>
      <div className="grid gap-5 xl:grid-cols-[1.5fr_1fr] items-start">
        <form className="card space-y-5" onSubmit={save}>
          <div className="grid sm:grid-cols-2 gap-4"><div><label className="label" htmlFor="name">Name</label><input id="name" required maxLength={80} className="field" value={p.name} onChange={(e) => set('name', e.target.value)} /></div>{sel('sex', 'Sex (for nutrient requirements)', [['', 'Not set'], ['female', 'Female'], ['male', 'Male']])}{num('age', 'Age', 18, 100, 1)}{num('height_cm', 'Height (cm)', 120, 230, 'any')}{num('weight_kg', 'Weight (kg)', 30, 250, 'any')}{sel('activity', 'Activity', o.activity.map((a) => [a, LABEL[a]]))}{sel('goal', 'Goal', Object.entries(o.goals))}{sel('diet', 'Diet', o.diets.map((d) => [d, LABEL[d]]))}</div>
          <fieldset><legend className="label">Allergies and foods to avoid</legend><div className="flex flex-wrap gap-2">{o.allergens.map((a) => { const on = p.avoid_tags.includes(a); return <button type="button" key={a} aria-pressed={on} className={`chip min-h-11 ${on ? 'chip-on' : ''}`} onClick={() => set('avoid_tags', on ? p.avoid_tags.filter((x) => x !== a) : [...p.avoid_tags, a])}>{LABEL[a]}</button> })}</div><p className="text-sm text-soft mt-2">Foods are tagged by their main ingredients only. With a serious allergy, always read the package label.</p></fieldset>
          <FoodPicker label="Foods I do not like" value={p.disliked_foods} onChange={(v) => set('disliked_foods', v)} height="max-h-44" />
          <button className="btn-main" disabled={busy}>{busy ? 'Saving…' : 'Save profile'}</button>
        </form>
        <section className="card"><h2 className="text-xl font-bold">Your daily targets</h2><dl className="mt-3 divide-y divide-mist">{[['kcal', 'Energy', 'kcal'], ['protein', 'Protein', 'g'], ['carbs', 'Carbohydrates', 'g'], ['fat', 'Fat', 'g'], ['fiber', 'Fiber', 'g'], ['iron', 'Iron', 'mg'], ['calcium', 'Calcium', 'mg'], ['vitamin_c', 'Vitamin C', 'mg'], ['vitamin_a', 'Vitamin A', 'µg'], ['folate', 'Folate', 'µg'], ['sodium', 'Sodium, at most', 'mg']].map(([k, l, u]) => <div key={k} className="flex justify-between py-2"><dt>{l}</dt><dd className="font-semibold tabular-nums">{fmt(r.targets[k])} {u}</dd></div>)}</dl>
          <h3 className="font-bold mt-4">How they are calculated</h3><ul className="text-sm text-soft mt-1 space-y-1 list-disc pl-5">{r.notes.map((n) => <li key={n}>{n}</li>)}<li>Vitamins and minerals: Dietary Reference Intakes for your age and sex. Needs in pregnancy, breastfeeding or illness are different.</li></ul></section>
      </div>
    </>
  )
}
