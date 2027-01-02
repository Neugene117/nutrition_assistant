import { useEffect, useMemo, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { AnimatePresence, motion } from 'motion/react'
import { ArrowUp, PersonStanding } from 'lucide-react'
import { api } from '../api'
import { useApp } from '../store'
import { Facts, fmt, Photo, Problem, Thumb } from '../components/ui'
import { OUT, Print, Writing } from '../components/motion'

export const SHELF = ['mango', 'avocado', 'tomato', 'papaya', 'strawberry', 'salmon', 'watermelon', 'egg', 'sweet_potato', 'banana', 'kidney_beans', 'spinach', 'chicken', 'milk', 'plantain', 'almonds', 'carrot', 'tilapia', 'orange', 'oats']
const REPLY = /^(yes|no|ok(ay)?|sure|thanks?( you)?)[.!]*$/i
/** A few words that answer the assistant ("yes", "a cup") are a reply, not a new question. */
const isReply = (q, before) => REPLY.test(q.trim()) || (q.length < 28 && !q.includes('?') && /\?(\s[^?]{0,70})?$/.test(before?.text.trim() ?? ''))
const words = (s) => String(s).replaceAll('_', ' ')
const bold = (t) => t.split(/\*\*(.+?)\*\*/g).map((x, i) => (i % 2 ? <strong key={i} className="font-bold">{x}</strong> : x))
/** "Eggs (boiled)" in a sentence: eggs */
const plain = (n) => n.replace(/\s*\(.*\)/, '').toLowerCase()

/** Plain text with **bold**, bullets and numbered lines. */
function Answer({ text }) {
  const out = []
  for (const l of text.split('\n')) {
    const kind = /^• /.test(l) ? 'ul' : /^\d+\. /.test(l) ? 'ol' : l.trim() ? (/^(Sources?:|This is general education)/.test(l) ? 'small' : 'p') : null
    if (!kind) continue
    if ((kind === 'ul' || kind === 'ol') && out.at(-1)?.kind === kind) out.at(-1).items.push(l.replace(/^(• |\d+\. )/, ''))
    else out.push({ kind, items: [kind === 'ul' || kind === 'ol' ? l.replace(/^(• |\d+\. )/, '') : l] })
  }
  return <div className="space-y-3.5 text-[1.06rem] leading-[1.6] break-words">{out.map((b, i) => b.kind === 'ul' ? <ul key={i}>{b.items.map((x, k) => <li key={k} className="flow-root py-2 border-t border-line first:border-ink last:border-b last:border-b-ink">{bold(x)}</li>)}</ul> : b.kind === 'ol' ? <ol key={i} className="list-decimal pl-6 space-y-1.5 marker:font-bold">{b.items.map((x, k) => <li key={k}>{bold(x)}</li>)}</ol> : <p key={i} className={b.kind === 'small' ? 'text-[.88rem] text-soft' : ''}>{bold(b.items[0])}</p>)}</div>
}

function Trace({ t, reasoning }) {
  const u = t.understood, c = t.control
  return (
    <details className="text-[.95rem]"><summary className="link min-h-9 inline-flex items-center">How I got this answer</summary>
      <div className="mt-1.5 bg-haze p-4 space-y-2.5">
        {u && <p><b>Understanding.</b> Question type “{words(u.intent)}”, {Math.round(u.confidence * 100)}% confident, decided by: {u.decided_by}.{u.used_as && ` Used as an ${u.used_as}.`} {u.entities.length > 0 && <>Found: {u.entities.map((e) => `${e.text} → ${words(e.id)}${e.certainty < 1 ? ` (${Math.round(e.certainty * 100)}%)` : ''}`).join(', ')}.</>}</p>}
        {c && <p><b>Control strategy.</b> Action “{words(c.action)}”. {c.reason}{c.considered?.length > 1 && ` Also possible: ${c.considered.filter((x) => x.action !== c.action).map((x) => words(x.action)).join(', ')}.`}</p>}
        {reasoning && <div><b>Reasoning ({reasoning.type}).</b><ol className="list-decimal pl-5 mt-1">{reasoning.steps.map((s, i) => <li key={i}>{s}</li>)}</ol></div>}
        {t.certainty && <p><b>Certainty.</b> {t.certainty.map((x) => `${x.food}: name ${Math.round(x.name * 100)}% × amount ${Math.round(x.quantity * 100)}% = ${Math.round(x.combined * 100)}% (${x.note})`).join('; ')}.</p>}
      </div></details>
  )
}

const MAIN = [['Total fat', 'fat', 1], ['Saturated fat', 'sat_fat', 0], ['Sodium', 'sodium', 1], ['Total carbohydrate', 'carbs', 1], ['Fiber', 'fiber', 0], ['Total sugars', 'sugars', 0], ['Protein', 'protein', 1]]
/** The real label of the food in the answer. It is folded away until somebody wants the numbers. */
function FoodLabel({ id }) {
  const { byId } = useApp(), food = byId[id], [open, setOpen] = useState(false), [a, setA] = useState(null), [err, setErr] = useState('')
  const show = async () => { setOpen(!open); if (!a) try { setA(await api(`/nutrition/foods/${id}?grams=${food.serving_g}`)) } catch (e) { setErr(e.message) } }
  const m = Object.fromEntries((a?.nutrients ?? []).map((n) => [n.id, n])), row = ([name, n, strong]) => ({ name, amount: n.reported ? n.amount : undefined, unit: n.unit, value: 'no data', pct: n.reported ? n.dv_percent : null, strong: !!strong, sub: !strong, bad: n.kind === 'limit' && n.dv_percent >= 20 })
  return (
    <div><button aria-expanded={open} onClick={show} className="link min-h-9">{open ? 'Fold the food label away' : 'See the food label'}</button>
      <AnimatePresence>{open && (a || err) && <motion.div initial={{ height: 0 }} animate={{ height: 'auto' }} exit={{ height: 0 }} transition={{ duration: 0.6, ease: OUT }} className="overflow-hidden">{err ? <Problem text={err} /> : <Facts className="max-w-[19rem] mt-2.5" top={<p className="flex justify-between font-extrabold gap-3"><span>Serving size</span><span className="text-right">{food.serving_label} ({food.serving_g}g)</span></p>} kcal={m.kcal.reported ? m.kcal.amount : '–'} rows={MAIN.map(([l, k, s]) => row([l, m[k], s]))} minor={a.nutrients.filter((n) => n.kind === 'benefit' && !['fiber', 'protein'].includes(n.id) && n.dv_percent >= 5).slice(0, 8).map((n) => ({ ...row([n.name, n, 0]), sub: false }))} note={`${a.source.name}, item ${a.source.ndb}`} />}</motion.div>}</AnimatePresence></div>
  )
}

function Pictures({ ids, fresh }) {
  const { byId } = useApp(), list = ids.filter((f) => byId[f])
  if (!list.length) return null
  if (list.length === 1) return <figure className={`float-right -mt-6 -mr-2 sm:-mr-5 ml-4 mb-1 w-[44%] max-w-[15.5rem] [shape-outside:ellipse(50%_48%_at_52%_50%)] ${fresh ? 'drop' : ''}`}><Photo id={list[0]} alt={byId[list[0]].name} className="w-full h-auto" /></figure>
  return <ul className="flex flex-wrap gap-x-5 gap-y-3 mb-5 clear-both">{list.map((f, i) => <li key={f} className={`w-[7.6rem] sm:w-36 ${fresh ? 'drop' : ''}`} style={{ animationDelay: `${i * 0.09}s` }}><Photo id={f} alt="" className="w-full h-auto" /><span className="block text-[.95rem] font-semibold leading-tight border-t-[1.5px] border-ink pt-1.5 mt-1">{byId[f].name}</span></li>)}</ul>
}

/** Foods to begin with. Pointing at one puts it on the table beside the body; a click writes the question. */
function Shelf({ onPeek, onAsk }) {
  const { byId } = useApp(), row = useRef(), t = useRef()
  const peek = (f) => { clearTimeout(t.current); t.current = setTimeout(() => onPeek?.(f), 130) }
  useEffect(() => () => clearTimeout(t.current), [])
  return (
    <div className="mt-9"><p className="text-soft mb-1.5">Or start with a food</p>
      <ul ref={row} className="flex gap-x-1 overflow-x-auto -mx-5 sm:-mx-10 px-5 sm:px-10 pb-3 snap-x scroll-px-5 sm:scroll-px-10 [scrollbar-width:thin]">{SHELF.filter((f) => byId[f]).map((f) => (
        <li key={f} className="snap-start shrink-0"><button onPointerEnter={() => peek(f)} onPointerLeave={() => clearTimeout(t.current)} onFocus={() => peek(f)} onClick={() => { onPeek?.(f); onAsk(`What are the benefits of ${plain(byId[f].name)}?`) }} className="group w-27 text-left">
          <Thumb id={f} size={104} className="transition-transform duration-500 ease-out group-hover:scale-[1.13] group-hover:-translate-y-1.5 group-active:scale-100" /><span className="block text-[.92rem] leading-tight px-1.5 pb-1.5 first-letter:uppercase group-hover:underline underline-offset-4 decoration-[1.5px]">{plain(byId[f].name)}</span></button></li>))}</ul></div>
  )
}

/** The conversation and the line to write on. details: also show how each answer was found (lecturer version). */
export default function Chat({ chat, onAnswer, onShow, onPeek, details = false }) {
  const { me } = useApp(), [text, setText] = useState(''), box = useRef(), scroll = useRef(), last = useRef(), fresh = useRef(null)
  const { msgs, busy, loading, error } = chat, empty = !msgs.length && !loading && !busy, tail = msgs.at(-1)
  // every question with its answer is one part of the sheet
  const parts = useMemo(() => { const p = []; for (const m of msgs) { if (m.role === 'user' || !p.length) p.push({ key: m.id, q: m.role === 'user' ? m : null, a: m.role === 'user' ? [] : [m] }); else p.at(-1).a.push(m) } return p }, [msgs])
  useEffect(() => { // a new question moves to the top of the view, so that its answer can be read from the first line
    const s = scroll.current; if (!s || !last.current) return
    s.scrollTo({ top: last.current.offsetTop, behavior: fresh.current ? 'smooth' : 'auto' })
  }, [parts.length, chat.id, loading])
  useEffect(() => { box.current?.focus({ preventScroll: true }) }, [chat.id])
  useEffect(() => { const b = box.current; b.style.height = 'auto'; b.style.height = `${Math.min(b.scrollHeight, 180)}px` }, [text])
  const send = async (t) => { if (!t.trim() || busy) return; setText(''); fresh.current = true; try { const r = await chat.send(t); if (r) { fresh.current = r.id; onAnswer?.(r) } } catch { setText(t) } box.current?.focus() }
  const form = (
    <form className={`relative w-full ${empty ? 'border-b-[1.5px] border-ink' : ''}`} onSubmit={(e) => { e.preventDefault(); send(text) }}>
      <div className={`${empty ? 'h-2.5' : 'h-0.5'} bg-ink transition-[height] duration-500 ease-out`} />
      <div className="flex items-end gap-3 py-2.5">
        <textarea ref={box} rows={1} aria-label="Your message" placeholder="Ask about a food, a nutrient or your body" maxLength={600} value={text} onChange={(e) => setText(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(text) } }} className={`flex-1 resize-none bg-transparent py-2 outline-none max-h-45 placeholder:text-soft/85 ${empty ? 'text-[1.25rem] sm:text-[1.4rem] leading-8' : 'text-[1.1rem] leading-7'}`} />
        <button aria-label="Send" disabled={busy || !text.trim()} className="group grid place-items-center size-12 shrink-0 rounded-full bg-ink text-white disabled:bg-haze disabled:text-soft transition-[background-color,color,transform] duration-200 enabled:active:scale-90"><ArrowUp size={22} strokeWidth={2.4} className="transition-transform duration-300 ease-out group-enabled:group-hover:-translate-y-0.5" /></button>
      </div>
    </form>
  )
  return (
    <section aria-label="Chat" className={`@container h-full min-h-0 flex flex-col ${empty ? 'overflow-auto' : ''}`}>
      {empty ? <div className="my-auto w-full max-w-[47rem] mx-auto px-5 sm:px-10 py-8">
        <h1 className="text-[clamp(2.2rem,10.6cqi,4.1rem)]! mb-8 sm:mb-10">Hello {me.name.split(' ')[0]}! <span className="block">How can I help you today?</span></h1>
        {form}<Shelf onPeek={onPeek} onAsk={(t) => { setText(t); box.current?.focus() }} />
      </div> : <>
        <div ref={scroll} className="relative min-h-0 flex-1 overflow-auto" aria-live="polite">
          <div className="max-w-[47rem] mx-auto px-5 sm:px-10 pb-[30dvh]">
            {parts.map((p, i) => { const end = i === parts.length - 1; return (
              <div key={p.key} ref={end ? last : null} className="pt-7 pb-5">
                {p.q && <motion.div initial={fresh.current && end ? { opacity: 0, y: 26 } : false} animate={{ opacity: 1, y: 0 }} transition={{ duration: 0.5, ease: OUT }}>{isReply(p.q.text, parts[i - 1]?.a.at(-1)) ? <p className="border-t-[1.5px] border-ink pt-2.5 mb-2 font-bold">{p.q.text}</p> : <><div className="bar-rule" /><p className="text-[1.6rem] sm:text-[1.95rem] leading-[1.06] font-extrabold tracking-[-.03em] mt-3 mb-5 break-words whitespace-pre-line text-balance">{p.q.text}</p></>}</motion.div>}
                {p.a.map((m) => { const now = m.id === fresh.current; return (
                  <article key={m.id} className="relative">
                    {m.foods?.length > 0 && <Pictures ids={m.foods} fresh={now} />}
                    <Print on={now} lines={m.text.length / 70}><Answer text={m.text} /></Print>
                    <div className="mt-5 space-y-4 clear-both">
                      {m.ask && m === tail && <div className="flex flex-wrap items-center gap-x-5 gap-y-3 border-t-[1.5px] border-ink pt-4"><p className="text-[1.15rem] font-bold tracking-[-.01em] flex-1 min-w-56 leading-snug">{m.ask}</p><button className="btn-main" disabled={busy} onClick={() => send('Yes')}><PersonStanding size={20} aria-hidden />Yes, explain</button></div>}
                      <div className="flex flex-wrap items-start gap-x-6 gap-y-1 empty:hidden">
                        {m.foods?.length === 1 && !m.explain && <FoodLabel id={m.foods[0]} />}
                        {m.scene && !m.explain && m !== tail && <button aria-label={`Show again in 3D: ${m.scene.title}`} onClick={() => onShow?.(m.scene)} className="link min-h-9">Show again in 3D</button>}
                      </div>
                      {details && m.open && <Link to={`/${m.open}`} className="btn-main">Open {m.open === 'planner' ? 'meal planner' : 'profile'}</Link>}
                      {details && m.trace && <Trace t={m.trace} reasoning={m.reasoning} />}
                    </div>
                  </article>) })}
                {end && busy && <Writing className="pt-1" />}
              </div>) })}
            {loading && <div className="pt-10"><Writing label="Loading…" /></div>}
          </div>
        </div>
        {error && <div className="px-5 sm:px-10 pb-2 w-full max-w-[47rem] mx-auto"><Problem text={error} /></div>}
        <div className="shrink-0 w-full max-w-[47rem] mx-auto px-5 sm:px-10 pb-2 sm:pb-4 bg-white">{form}</div>
      </>}
      {empty && error && <div className="px-5 sm:px-10 pb-5 w-full max-w-[47rem] mx-auto"><Problem text={error} /></div>}
    </section>
  )
}
