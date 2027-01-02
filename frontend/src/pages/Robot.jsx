import { useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { motion } from 'motion/react'
import { Pause, Play } from 'lucide-react'
import Stage from '../three/Stage'
import Kitchen from '../three/Kitchen'
import { api, post } from '../api'
import { useApp, useLoad } from '../store'
import { FoodPicker, Loading, Problem } from '../components/ui'

// what kind of thing the robot reports, in one word
const KIND = { perceive: 'Sense', localise: 'Locate', target: 'Goal', plan: 'Plan', replan: 'Replan', obstacle: 'Blocked', arrive: 'Arrive', deliver: 'Deliver', done: 'Done', fail: 'Stop' }, WARN = ['replan', 'obstacle', 'fail']

export default function Robot() {
  const { byId, say } = useApp(), [q] = useSearchParams()
  const { data: l, error, reload } = useLoad(() => api('/robot/layout'), [])
  const start = (q.get('foods') ?? '').split(',').filter((f) => byId[f]).slice(0, 5)
  const [foods, setFoods] = useState(start.length ? start : ['banana', 'white_rice', 'kidney_beans']), [obs, setObs] = useState([[9, 3], [9, 2], [9, 1], [10, 3], [2, 6]])
  const [run, setRun] = useState(null), [step, setStep] = useState(0), [playing, setPlaying] = useState(false), [fast, setFast] = useState(false), log = useRef()
  const ms = fast ? 150 : 380
  useEffect(() => { if (!playing || !run) return; if (step >= run.frames.length - 1) { setPlaying(false); return } const t = setTimeout(() => setStep(step + 1), run.frames[step].event === 'move' ? ms : ms * 1.7); return () => clearTimeout(t) }, [playing, step, run, ms])
  const lines = run ? run.log.filter((x) => x.step <= step) : []
  useEffect(() => { if (log.current) log.current.scrollTop = log.current.scrollHeight }, [lines.length])
  if (error) return <Problem text={error} retry={reload} />
  if (!l) return <Loading />
  const cell = (c) => {
    const inF = l.furniture.some((f) => c[0] >= f.x && c[0] < f.x + f.w && c[1] >= f.y && c[1] < f.y + f.d)
    if (inF || String(c) === String(l.home) || c[0] < 0 || c[1] < 0 || c[0] >= l.width || c[1] >= l.height) return
    setObs((o) => (o.some((x) => String(x) === String(c)) ? o.filter((x) => String(x) !== String(c)) : [...o, c]))
  }
  const go = async () => { try { const r = await post('/robot/run', { food_ids: foods, obstacles: obs }); setRun(r); setStep(0); setPlaying(true) } catch (e) { say(e.message, true) } }
  const past = run ? run.frames.slice(0, step + 1) : [], count = (e) => past.filter((f) => f.event === e).length
  return (
    <div className="grid xl:grid-cols-[minmax(0,1fr)_410px] items-start">
      <section className="paper relative overflow-hidden h-[74dvh] min-h-[440px] xl:h-dvh xl:sticky xl:top-0">
        <Stage studio shadows span={9} lamp={1.6} camera={{ position: [0, 10.5, 10], fov: 36 }} label="3D kitchen with a robot"><Kitchen layout={l} run={run} step={step} speed={ms / 1000} playing={playing} planned={obs} onCell={cell} /></Stage>
        <div className="absolute inset-x-3 bottom-3 sm:inset-x-6 sm:bottom-6 sheet px-4 py-3 flex flex-wrap items-center gap-x-5 gap-y-2">
          {run ? <><button className="btn-main" onClick={() => { if (step >= run.frames.length - 1) setStep(0); setPlaying(!playing) }}>{playing ? <Pause size={18} aria-hidden /> : <Play size={18} aria-hidden />}{playing ? 'Pause' : 'Play'}</button><input type="range" aria-label="Simulation step" min="0" max={run.frames.length - 1} value={step} onChange={(e) => { setPlaying(false); setStep(+e.target.value) }} className="flex-1 min-w-40 accent-ink h-11" /><label className="flex items-center gap-2 min-h-11 font-medium"><input type="checkbox" className="size-5 accent-ink" checked={fast} onChange={(e) => setFast(e.target.checked)} />Fast</label><button className="btn-ghost" onClick={() => { setRun(null); setPlaying(false); setStep(0) }}>Change the task</button></> : <><button className="btn-main" disabled={!foods.length} onClick={go}>Start the robot</button><p className="text-soft flex-1 min-w-52">Click a floor tile to put a box there or take it away.</p></>}
        </div>
      </section>
      <div className="px-5 py-9 sm:px-10 xl:px-8 xl:py-14">
        <h1>Kitchen robot</h1><p className="text-soft text-[1.05rem] leading-snug mt-3.5 mb-9">A simulated robot finds the foods for your meal. It knows the furniture, but discovers the boxes only when its sensor sees them.</p>
        {!run ? <FoodPicker label="Foods to collect" value={foods} onChange={setFoods} max={5} height="max-h-[420px]" /> : <section>
          <dl className="grid grid-cols-4 gap-3 mb-8 border-t-[10px] border-ink pt-3">{[[`${count('drop')}/${run.items.length}`, 'delivered'], [count('move'), 'moves'], [count('replan'), 'replans'], [run.stats.collisions, 'collisions']].map(([v, k]) => <div key={k} className="flex flex-col-reverse"><dt className="text-[.9rem] text-soft">{k}</dt><dd className="font-black text-[2.1rem] leading-none tracking-[-.05em] num">{v}</dd></div>)}</dl>
          <h2>Robot report <span className="font-normal text-soft text-base tracking-normal">position ({run.frames[step].pos.join(', ')})</span></h2>
          <ol ref={log} className="mt-3 text-[.95rem] h-[430px] overflow-auto border-t-[1.5px] border-ink divide-y divide-line">{lines.map((x, i) => <motion.li key={i} initial={{ opacity: 0, x: 16 }} animate={{ opacity: 1, x: 0 }} transition={{ duration: 0.35 }} className="grid grid-cols-[4.8rem_minmax(0,1fr)] gap-2 py-2"><b className={WARN.includes(x.kind) ? 'text-tomato' : ''}>{KIND[x.kind] ?? x.kind}</b><span>{x.text}</span></motion.li>)}</ol></section>}
      </div>
    </div>
  )
}
