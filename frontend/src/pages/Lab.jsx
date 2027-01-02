import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { api, post } from '../api'
import { useApp } from '../store'
import { FoodPicker, Problem, Title } from '../components/ui'
import { Roll } from '../components/motion'

const Panel = ({ title, children, className = '' }) => <section className={`border-t-[10px] border-ink pt-3.5 ${className}`}><h2 className="mb-4 text-[1.6rem]! font-extrabold!">{title}</h2>{children}</section>
const Num = ({ label, value, onChange, ...p }) => <label className="block"><span className="label">{label}</span><input type="number" className="field" value={value} onChange={(e) => onChange(+e.target.value)} {...p} /></label>
const Pick = ({ label, value, onChange, options }) => <label className="block"><span className="label">{label}</span><select className="field" value={value} onChange={(e) => onChange(e.target.value)}>{options.map(([v, t]) => <option key={v} value={v}>{t}</option>)}</select></label>
const Go = ({ busy, ...p }) => <button className="btn-main w-full mt-4" disabled={busy} {...p}>{busy ? 'Running…' : 'Run the algorithm'}</button>
const Code = ({ children }) => <code className="text-[.86rem] bg-haze px-1.5 py-0.5 break-words box-decoration-clone">{children}</code>
const fact = (f) => (f[0] === 'not' ? `not ${fact(f.slice(1))}` : `${f[0]}(${f.slice(1).join(', ')})`)

function useRun(path, body) {
  const [r, setR] = useState(null), [err, setErr] = useState(''), [busy, setBusy] = useState(false)
  const run = async () => { setBusy(true); setErr(''); try { setR(await post(path, body)) } catch (e) { setErr(e.message) } finally { setBusy(false) } }
  useEffect(() => { run() }, []) // eslint-disable-line react-hooks/exhaustive-deps
  return { r, err, busy, run }
}
const Two = ({ left, children, err }) => <div className="grid gap-x-14 gap-y-10 lg:grid-cols-[340px_minmax(0,1fr)] items-start"><div className="tool">{left}</div><div className="space-y-12 min-w-0">{err && <Problem text={err} />}{children}</div></div>

function Tree({ n, label }) {
  return <li className="mt-1.5"><Code>{label ? label(n) : fact(n.fact)}</Code>{n.by && <span className="text-[.94rem] text-soft ml-2">{n.by === 'known fact' || n.by.startsWith('could') ? n.by : `by ${n.by}: ${n.name}`}</span>}{n.because?.length > 0 && <ul className="border-l border-edge ml-2 pl-4">{n.because.map((c, i) => <Tree key={i} n={c} />)}</ul>}
    {n.reasons?.map((r, i) => <div key={i} className="border-l border-ink ml-2 pl-4 mt-1"><p className="text-[.94rem]"><b>{r.rule}</b> {r.text}</p>{r.because.length > 0 && <ul>{r.because.map((c, j) => <Tree key={j} n={c} />)}</ul>}</div>)}</li>
}

function SearchTab() {
  const { byId } = useApp()
  const [b, setB] = useState({ food_ids: ['egg', 'kidney_beans', 'white_rice', 'spinach', 'avocado', 'tilapia', 'sweet_potato', 'banana', 'chicken', 'peanuts', 'carrot', 'pasta', 'yogurt', 'tomato'], k: 4, kcal: 650, protein: 35, carbs: 80, fat: 20 })
  const { r, err, busy, run } = useRun('/lab/search', b), set = (k) => (v) => setB({ ...b, [k]: v })
  const names = (ids) => ids.map((i) => byId[i].name).join(' + ') || 'empty meal'
  const Res = ({ x, note }) => <div><h3>{x.algorithm}</h3><p className="mt-1.5"><b className="text-[3.4rem] leading-none font-black tracking-[-.05em]"><Roll value={x.evaluated} from={0} /></b> <span className="text-soft">{note}</span></p><p className="text-[.94rem] text-soft">{x.ms} ms{x.generated ? `, ${x.generated.toLocaleString('en')} states generated` : ''}</p><p className="mt-3 text-[.94rem]"><b>Best meal:</b> {x.best.names.join(', ')}</p><p className="text-[.94rem] text-soft">Cost {x.best.cost}. {Math.round(x.best.totals.kcal)} kcal, protein {x.best.totals.protein} g, carbs {x.best.totals.carbs} g, fat {x.best.totals.fat} g</p></div>
  return (
    <Two err={err} left={<><FoodPicker value={b.food_ids} onChange={set('food_ids')} max={22} height="max-h-40" /><div className="grid grid-cols-2 gap-3 mt-4"><Num label="Foods per meal" min={2} max={5} value={b.k} onChange={set('k')} /><Num label="Energy (kcal)" value={b.kcal} onChange={set('kcal')} /><Num label="Protein (g)" value={b.protein} onChange={set('protein')} /><Num label="Carbs (g)" value={b.carbs} onChange={set('carbs')} /><Num label="Fat (g)" value={b.fat} onChange={set('fat')} /></div><Go busy={busy} onClick={run} /></>}>
      {r && <><Panel title="Output: both searches side by side"><div className="grid md:grid-cols-2 gap-x-12 gap-y-8">{r.brute ? <Res x={r.brute} note="combinations checked, every one" /> : <p className="text-soft">{r.note}</p>}<Res x={r.heuristic} note={`states expanded of ${r.heuristic.total.toLocaleString('en')} combinations`} /></div>
        {r.brute && <p className="mt-6 bg-leaflt shadow-[inset_5px_0_0_var(--color-leaf)] px-4 py-3">{r.same_cost ? 'Both found the same best cost.' : 'The costs differ.'} A* expanded {r.reduction}% fewer states. Each A* step does more work, so on small lists the time saved is smaller than the states saved.</p>}</Panel>
        <div className="grid gap-12 xl:grid-cols-2">{r.brute && <Panel title="Brute-force steps"><ol className="space-y-2 text-[.94rem]">{r.brute.steps.map((s) => <li key={s.checked} className="flex gap-3"><span className="text-soft tabular-nums w-12 shrink-0">#{s.checked}</span><span>{s.names.join(' + ')}<span className={`block ${s.note === 'new best' ? 'text-leafdk font-semibold' : 'text-soft'}`}>cost {s.cost}, {s.note}</span></span></li>)}</ol></Panel>}
          <Panel title="A* steps"><ol className="space-y-2 text-[.94rem]">{r.heuristic.steps.map((s, i) => <li key={i} className="flex gap-3"><span className="text-soft tabular-nums w-12 shrink-0">#{s.expanded}</span><span>{names(s.chosen)}<span className={`block ${s.goal ? 'text-leafdk font-semibold' : 'text-soft'}`}>{s.goal ? `goal reached, cost ${s.f}` : `best cost still possible ${s.f}, ${s.frontier} states waiting`}</span></span></li>)}</ol></Panel></div>
        <Panel title="How it works"><p>The cost adds the distance from the energy, protein, carbohydrate and fat targets, any fiber shortfall, sodium above 800 mg, and missing food groups. The A* heuristic asks: if the best possible foods were added next, how low could the cost still go? This guess is never too high, so the first complete meal A* reaches is a true optimum.</p></Panel></>}
    </Two>
  )
}

const GOALS = [['balanced', 'Balanced diet'], ['build_muscle', 'Build muscle'], ['lose_weight', 'Lose weight'], ['gain_weight', 'Gain weight'], ['more_iron', 'More iron'], ['bone_health', 'Bone health'], ['more_fiber', 'More fiber']], DIETS = [['none', 'None'], ['pescatarian', 'Pescatarian'], ['vegetarian', 'Vegetarian'], ['vegan', 'Vegan']]
function ForwardTab() {
  const [b, setB] = useState({ goal: 'balanced', diet: 'vegetarian', avoid: ['nuts'], intake: { protein: 40, iron: 90, sodium: 110 } })
  const { r, err, busy, run } = useRun('/lab/forward', b), eat = (k) => (v) => setB({ ...b, intake: { ...b.intake, [k]: v } })
  return (
    <Two err={err} left={<div className="space-y-3"><Pick label="Goal" value={b.goal} onChange={(v) => setB({ ...b, goal: v })} options={GOALS} /><Pick label="Diet" value={b.diet} onChange={(v) => setB({ ...b, diet: v })} options={DIETS} /><Pick label="Allergy" value={b.avoid[0] ?? ''} onChange={(v) => setB({ ...b, avoid: v ? [v] : [] })} options={[['', 'None'], ...['nuts', 'dairy', 'egg', 'fish', 'soy', 'gluten'].map((x) => [x, x])]} /><Num label="Protein eaten (% of target)" value={b.intake.protein} onChange={eat('protein')} /><Num label="Iron eaten (% of target)" value={b.intake.iron} onChange={eat('iron')} /><Num label="Sodium eaten (% of limit)" value={b.intake.sodium} onChange={eat('sodium')} /><Go busy={busy} onClick={run} /></div>}>
      {r && <><Panel title="Input facts about the user"><div className="flex flex-wrap gap-1.5">{r.given.map((g) => <Code key={fact(g)}>{fact(g)}</Code>)}</div><p className="text-soft mt-3">Together with {r.known_facts.toLocaleString('en')} facts from the knowledge base.</p></Panel>
        <Panel title={`Processing: ${r.fired} rule firings in ${r.cycles} match cycles, ${r.derived} new facts`}><div>{r.rules.map((g) => <details key={g.rule} className="group border-t border-line first:border-0"><summary className="py-2.5 group-open:font-semibold hover:underline"><b>{g.rule}</b> {g.name} <span className="text-soft">fired {g.fired === 1 ? 'once' : `${g.fired} times`}</span></summary><ul className="mb-4 space-y-2 text-[.94rem]">{g.examples.map((e, i) => <li key={i}><Code>{e.used.map(fact).join(' and ')}</Code> gives <Code>{fact(e.adds)}</Code> <span className="text-soft">certainty {e.cf}</span></li>)}</ul></details>)}</div></Panel>
        <Panel title={`Output: ${r.total_conclusions} recommendations`}>{r.conclusions.length ? <ul className="grid sm:grid-cols-2 gap-x-6 gap-y-1">{r.conclusions.map((c) => <li key={c.food + c.nutrient} className="flex justify-between gap-3 border-t border-line py-1.5"><span>{c.food} <span className="text-soft">for {c.nutrient}</span></span><b className="tabular-nums">{Math.round(c.cf * 100)}%</b></li>)}</ul> : <p className="text-soft">No need was found, so nothing is recommended.</p>}</Panel>
        {r.explanation && <Panel title="Explanation of the first conclusion"><ul><Tree n={r.explanation} /></ul></Panel>}</>}
    </Two>
  )
}

function BackwardTab() {
  const [b, setB] = useState({ nutrient: 'protein', diet: 'vegan', avoid: [], goal: 'balanced' })
  const { r, err, busy, run } = useRun('/lab/backward', b)
  return (
    <Two err={err} left={<div className="space-y-3"><Pick label="Goal: find foods to increase" value={b.nutrient} onChange={(v) => setB({ ...b, nutrient: v })} options={['protein', 'iron', 'calcium', 'fiber', 'vitamin_a', 'vitamin_c', 'vitamin_d', 'vitamin_b12', 'folate', 'potassium', 'zinc'].map((x) => [x, x.replace('_', ' ')])} /><Pick label="Diet" value={b.diet} onChange={(v) => setB({ ...b, diet: v })} options={DIETS} /><Pick label="Allergy" value={b.avoid[0] ?? ''} onChange={(v) => setB({ ...b, avoid: v ? [v] : [] })} options={[['', 'None'], ...['nuts', 'dairy', 'egg', 'fish', 'soy', 'gluten'].map((x) => [x, x])]} /><Go busy={busy} onClick={run} /></div>}>
      {r && <><Panel title="Input: the goal to prove"><Code>{fact(r.goal)}</Code></Panel>
        <Panel title={`Processing: ${r.visited} goals examined`}><ol className="text-[.94rem] space-y-1 max-h-96 overflow-auto">{r.trace.map((t, i) => <li key={i} style={{ paddingLeft: t.depth * 18 }}><span className={t.kind === 'rule' ? 'font-semibold' : 'text-soft'}>{t.text}</span>{t.kind === 'rule' && <> to prove <Code>{fact(t.goal)}</Code></>}{t.kind === 'fact' && <> <Code>{fact(t.goal)}</Code></>}</li>)}</ol></Panel>
        <Panel title={`Output: ${r.answers.length} foods proven`}>{r.answers.length ? <p>{r.answers.map((a) => `${a.food} (${Math.round(a.cf * 100)}%)`).join(', ')}</p> : <p className="text-soft">The goal cannot be proven for this diet: no allowed food reaches 10% of the Daily Value.</p>}<p className="mt-4 bg-leaflt px-4 py-3 shadow-[inset_5px_0_0_var(--color-leaf)]">{r.agrees_with_forward ? 'Cross-check passed: forward chaining reaches exactly the same foods.' : 'Cross-check failed: forward chaining gives a different result.'}</p></Panel>
        {r.proof && <Panel title={`Explanation: proof tree for ${r.answers[0].food}`}><ul><Tree n={r.proof} /></ul></Panel>}</>}
    </Two>
  )
}

function RulesTab() {
  const { byId } = useApp()
  const [d, setD] = useState(null), [err, setErr] = useState(''), [f, setF] = useState(['egg']), [k, setK] = useState(null)
  useEffect(() => { api('/lab/rules').then(setD).catch((e) => setErr(e.message)) }, [])
  useEffect(() => { if (f[0]) api(`/lab/facts?subject=${f[0]}`).then(setK).catch((e) => setErr(e.message)); else setK(null) }, [f])
  return (
    <Two err={err} left={<><FoodPicker label="Show facts for" value={f} onChange={(v) => setF(v.slice(-1))} max={2} height="max-h-72" /></>}>
      {k && <Panel title={`Symbolic knowledge about ${byId[f[0]]?.name ?? k.food}`}><div className="flex flex-wrap gap-1.5">{k.facts.map((x) => <Code key={fact(x)}>{fact(x)}</Code>)}</div>{k.links.length > 0 && <><h3 className="mt-6 mb-2">Links to body functions, derived by rule R14</h3><ul className="text-[.94rem] list-disc pl-5">{k.links.map((l) => <li key={l}>{l}</li>)}</ul></>}</Panel>}
      {d && <Panel title={`Rule base: ${d.rules.length} rules, ${d.facts.toLocaleString('en')} facts, ${d.foods} foods`}><ul>{d.rules.map((r) => <li key={r.id} className="border-t border-line first:border-0 py-3.5 first:pt-0"><p><b>{r.id}</b> {r.name} <span className="text-soft text-[.94rem]">certainty factor {r.cf}</span></p><p className="text-[.94rem] mt-1.5 leading-7"><b>IF</b> {r.IF.map((x, i) => <span key={i}>{i > 0 && <b> AND </b>}<Code>{x}</Code></span>)} <b>THEN</b> <Code>{r.THEN}</Code></p></li>)}</ul></Panel>}
    </Two>
  )
}

function PlanTab() {
  const { byId } = useApp()
  const [ids, setIds] = useState(['egg', 'banana', 'white_rice']), [miss, setMiss] = useState(['banana'])
  const { r, err, busy, run } = useRun('/lab/planning', { food_ids: ids, missing: miss.filter((m) => ids.includes(m)), meal: 'lunch' })
  return (
    <Two err={err} left={<><FoodPicker label="Foods in the meal" value={ids} onChange={setIds} max={4} height="max-h-48" /><fieldset className="mt-4"><legend className="label">Not at home</legend>{ids.map((i) => <label key={i} className="flex items-center gap-2 min-h-10"><input type="checkbox" className="size-5 accent-ink" checked={miss.includes(i)} onChange={(e) => setMiss(e.target.checked ? [...miss, i] : miss.filter((x) => x !== i))} />{byId[i].name}</label>)}</fieldset><Go busy={busy || !ids.length} onClick={run} /></>}>
      {r && <><Panel title="Input: initial state and goal"><p className="leading-8"><b>Start</b> {r.initial.map((x) => <span key={x}><Code>{x}</Code> </span>)}</p><p className="leading-8"><b>Goal</b> <Code>{r.goal[0]}</Code></p></Panel>
        <Panel title={`Output: plan of ${r.steps.length} actions, cost ${r.cost}`}><p className="text-soft mb-3">{r.operators} possible actions, {r.expanded} states expanded. {r.valid ? 'Checked step by step: the goal is reached.' : r.check}</p><ol>{r.steps.map((s, i) => <li key={i} className="border-t border-line first:border-0"><details><summary className="py-2.5 hover:underline"><span className="text-soft tabular-nums inline-block w-8">{i + 1}</span><b>{s.name}</b></summary><div className="text-[.94rem] mb-4 ml-8 space-y-1 leading-7"><p><b>Needs</b> {s.pre.length ? s.pre.map((x) => <span key={x}><Code>{x}</Code> </span>) : 'nothing'}</p><p><b>Adds</b> {s.add.map((x) => <Code key={x}>{x}</Code>)}</p>{s.delete.length > 0 && <p><b>Removes</b> {s.delete.map((x) => <Code key={x}>{x}</Code>)}</p>}<p><b>State after</b> {s.state.map((x) => <span key={x}><Code>{x}</Code> </span>)}</p></div></details></li>)}</ol></Panel>
        <Panel title="How it works"><p>Each action has conditions, effects it adds and facts it removes (STRIPS). A* searches forward from the start state. Its h_max heuristic ignores what actions remove, which gives a cost that is never too high, so the plan found is the cheapest. Buying a food costs 5, every other action costs 1.</p></Panel></>}
    </Two>
  )
}

function DoubtTab() {
  const [text, setText] = useState('I ate chiken, 200 g of rice and injera')
  const { r, err, busy, run } = useRun('/lab/uncertainty', { text })
  return (
    <Two err={err} left={<form onSubmit={(e) => { e.preventDefault(); run() }}><label className="label" htmlFor="t">Type a meal with mistakes or gaps</label><textarea id="t" rows={3} maxLength={300} className="field" value={text} onChange={(e) => setText(e.target.value)} /><Go busy={busy || !text.trim()} /></form>}>
      {r && <><Panel title="Processing: language understanding"><p>Intent: <b>{r.intent.replaceAll('_', ' ')}</b>. The model read <Code>{r.shape}</Code></p><div className="mt-3 space-y-2 max-w-md">{r.alternatives.map((a) => <div key={a.intent} className="grid grid-cols-[9rem_1fr_3rem] items-center gap-2 text-[.94rem]"><span>{a.intent.replaceAll('_', ' ')}</span><span className="h-2 bg-haze overflow-hidden"><span className="block h-full bg-ink" style={{ width: `${a.confidence * 100}%` }} /></span><span className="text-right tabular-nums">{Math.round(a.confidence * 100)}%</span></div>)}</div></Panel>
        <Panel title="Output: how certain each food is">{r.items.length > 0 && <div className="overflow-x-auto"><table className="w-full text-[.94rem] min-w-[600px] [&_td]:py-2 [&_td]:pr-3 [&_th]:pr-3"><thead><tr className="text-left text-soft"><th className="py-2 font-semibold">Typed</th><th className="font-semibold">Read as</th><th className="font-semibold">Name</th><th className="font-semibold">Amount</th><th className="font-semibold">Combined</th><th className="font-semibold">Energy</th><th className="font-semibold">Decision</th></tr></thead><tbody>{r.items.map((i) => <tr key={i.typed} className="border-t border-line align-top"><td>{i.typed}</td><td>{i.food}</td><td>{Math.round(i.name_certainty * 100)}%</td><td>{i.grams} g, {Math.round(i.quantity_certainty * 100)}%</td><td><b>{Math.round(i.certainty * 100)}%</b></td><td>{i.kcal_low === i.kcal_high ? `${i.kcal} kcal` : `${i.kcal_low} to ${i.kcal_high} kcal`}</td><td>{i.decision}</td></tr>)}</tbody></table></div>}
          {r.unknown.map((u) => <p key={u.text} className="note mt-4">“{u.text}” is not in the knowledge base. No nutrients are invented for it.{u.suggestions.length > 0 && ` Closest names: ${u.suggestions.map((s) => s.name).join(', ')}.`}</p>)}{!r.items.length && !r.unknown.length && <p className="text-soft">No food was found in this text.</p>}</Panel>
        <Panel title="Control strategy: what happens next"><p>Next action: <b>{r.control.action.replaceAll('_', ' ')}</b>. {r.control.reason}</p><p className="text-soft text-[.94rem] mt-1">Matching actions by priority: {r.control.considered.sort((a, b) => b.priority - a.priority).map((c) => `${c.action.replaceAll('_', ' ')} (${c.priority})`).join(', ')}</p></Panel></>}
    </Two>
  )
}

const MAP = [['A. Symbolic processing', 'Facts such as contains(egg, protein) built from USDA data', 'expert_system/knowledge_base.py', 'Knowledge and rules'], ['B. Brute-force search', 'Tries every food combination', 'ai_search/search.py', 'Search'], ['C. Heuristic search', 'A* and beam search over the same problem', 'ai_search/search.py', 'Search'], ['D. Control strategies', 'Priority rules choose the next action', 'reasoning/control.py', 'Uncertainty'], ['E. Forward reasoning', 'From user facts to recommendations', 'reasoning/engine.py', 'Forward chaining'], ['F. Backward reasoning', 'From a goal back to facts', 'reasoning/engine.py', 'Backward chaining'], ['G. Uncertain knowledge', 'Certainty factors, ranges and questions to the user', 'nlp_assistant/, image_recognition/', 'Uncertainty'], ['H. Expert system', 'Knowledge base, rules, engine, interface, explanations', 'expert_system/, recommendations/', 'Knowledge and rules'], ['I. Classical planning', 'STRIPS actions with an A* planner', 'meal_planning/strips.py', 'Planning'], ['J. Planning and acting', 'Plan, confirm, replace a missing food, record', 'meal_planning/service.py', '/planner'], ['K. Communicating', 'Dialogue that asks and remembers', 'nlp_assistant/service.py', '/assistant'], ['L. Perceiving', 'Text, amounts and photos', 'image_recognition/vision.py', '/foods'], ['M. Natural language processing', 'Intent classifier and food name recognition', 'nlp_assistant/understanding.py', 'Uncertainty'], ['N. Robotics', 'Robot senses, plans a path and replans', 'robotics/simulation.py', '/robot']]
const TABS = { 'Course map': null, Search: SearchTab, 'Forward chaining': ForwardTab, 'Backward chaining': BackwardTab, 'Knowledge and rules': RulesTab, Planning: PlanTab, Uncertainty: DoubtTab }

export default function Lab() {
  const [tab, setTab] = useState('Course map'), T = TABS[tab]
  return (
    <>
      <Title text="Run each course algorithm on your own input and see its steps, result and explanation. Nothing here is pre-recorded.">AI lab</Title>
      <div className="tabs mb-10" role="group" aria-label="Algorithm">{Object.keys(TABS).map((t) => <button key={t} aria-pressed={tab === t} onClick={() => setTab(t)} className={`tab ${tab === t ? 'tab-on' : ''}`}>{t}</button>)}<Link className="tab inline-flex items-center" to="/robot">Robot path planning</Link></div>
      {T ? <T key={tab} /> : <section><h2 className="mb-5 text-[2rem]! font-extrabold!">Where each course topic is implemented</h2><ul>{MAP.map(([a, b, c, d]) => <li key={a} className="grid sm:grid-cols-[1.1fr_1.6fr_1.3fr_4rem] gap-x-6 gap-y-1 items-center border-t border-line py-2.5"><b>{a}</b><span>{b}</span><span><Code>{c}</Code></span>{d[0] === '/' ? <Link className="link min-h-9 flex items-center" to={d}>Open</Link> : <button className="link min-h-9 text-left" onClick={() => setTab(d)}>Try it</button>}</li>)}</ul></section>}
    </>
  )
}
