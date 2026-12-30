import { useEffect, useRef, useState } from 'react'
import { useSearchParams } from 'react-router-dom'
import { Pause, Play, RotateCcw } from 'lucide-react'
import Stage from '../three/Stage'
import Kitchen from '../three/Kitchen'
import { api, post } from '../api'
import { useApp, useLoad } from '../store'
import { FoodPicker, Loading, Problem, Title } from '../components/ui'

const DOT = { perceive: '#2f6f9f', localise: '#2f6f9f', target: '#0b7a5e', plan: '#dd9a22', replan: '#c93f1c', obstacle: '#c93f1c', arrive: '#0b7a5e', deliver: '#0b7a5e', done: '#0b7a5e', fail: '#c93f1c' }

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
    <>
      <Title text="A simulated robot finds the foods for your meal. It knows the furniture, but discovers the boxes only when its sensor sees them.">Kitchen robot</Title>
      <div className="grid gap-5 xl:grid-cols-[1.6fr_1fr] items-start">
        <div>
          <section className="stage h-[400px] sm:h-[560px]"><Stage camera={{ position: [0, 10.5, 10], fov: 42 }} shadows label="3D kitchen with a robot"><Kitchen layout={l} run={run} step={step} speed={ms / 1000} playing={playing} planned={obs} onCell={cell} /></Stage>
            {!run && <p className="absolute left-4 bottom-3 text-sm text-white/80 pointer-events-none">Click a floor square to add or remove a box</p>}</section>
          <div className="card mt-4 flex flex-wrap items-center gap-3">
            {run ? <><button className="btn-main" onClick={() => { if (step >= run.frames.length - 1) setStep(0); setPlaying(!playing) }}>{playing ? <Pause size={18} aria-hidden /> : <Play size={18} aria-hidden />}{playing ? 'Pause' : 'Play'}</button><button className="btn-ghost" onClick={() => { setRun(null); setPlaying(false); setStep(0) }}><RotateCcw size={16} aria-hidden />Change the task</button><input type="range" aria-label="Simulation step" min="0" max={run.frames.length - 1} value={step} onChange={(e) => { setPlaying(false); setStep(+e.target.value) }} className="flex-1 min-w-40 accent-leaf h-11" /><label className="flex items-center gap-2 min-h-11"><input type="checkbox" className="w-5 h-5 accent-leaf" checked={fast} onChange={(e) => setFast(e.target.checked)} />Fast</label></> : <button className="btn-main" disabled={!foods.length} onClick={go}><Play size={18} aria-hidden />Start the robot</button>}
          </div>
        </div>
        {!run ? <section className="card"><FoodPicker label="Foods to collect" value={foods} onChange={setFoods} max={5} height="max-h-[420px]" /></section> : <section className="card">
          <dl className="grid grid-cols-4 gap-2 text-center mb-4">{[[`${count('drop')}/${run.items.length}`, 'delivered'], [count('move'), 'moves'], [count('replan'), 'replans'], [run.stats.collisions, 'collisions']].map(([v, k]) => <div key={k} className="rounded-xl bg-mist py-2 flex flex-col-reverse"><dt className="text-xs text-soft">{k}</dt><dd className="font-display font-bold text-xl">{v}</dd></div>)}</dl>
          <h2 className="font-bold mb-2">Robot report <span className="font-normal text-soft text-sm">position ({run.frames[step].pos.join(', ')})</span></h2>
          <ol ref={log} className="space-y-1.5 text-sm h-[420px] overflow-auto pr-1">{lines.map((x, i) => <li key={i} className="flex gap-2"><span className="w-2 h-2 rounded-full mt-1.5 shrink-0" style={{ background: DOT[x.kind] }} />{x.text}</li>)}</ol></section>}
      </div>
    </>
  )
}
