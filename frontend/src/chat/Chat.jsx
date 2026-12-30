import { useEffect, useRef, useState } from 'react'
import { Link } from 'react-router-dom'
import { ArrowUp, PersonStanding } from 'lucide-react'
import { useApp } from '../store'
import { Problem, Thumb } from '../components/ui'

const words = (s) => String(s).replaceAll('_', ' ')
const bold = (t) => t.split(/\*\*(.+?)\*\*/g).map((x, i) => (i % 2 ? <strong key={i} className="font-semibold">{x}</strong> : x))

/** Plain text with **bold**, bullets and numbered lines. */
function Answer({ text }) {
  const out = []
  for (const l of text.split('\n')) {
    const kind = /^• /.test(l) ? 'ul' : /^\d+\. /.test(l) ? 'ol' : l.trim() ? (/^(Sources?:|This is general education)/.test(l) ? 'small' : 'p') : null
    if (!kind) continue
    if ((kind === 'ul' || kind === 'ol') && out.at(-1)?.kind === kind) out.at(-1).items.push(l.replace(/^(• |\d+\. )/, ''))
    else out.push({ kind, items: [kind === 'ul' || kind === 'ol' ? l.replace(/^(• |\d+\. )/, '') : l] })
  }
  return <div className="space-y-3 leading-relaxed break-words">{out.map((b, i) => b.kind === 'ul' ? <ul key={i} className="list-disc pl-5 space-y-1.5 marker:text-leaf">{b.items.map((x, k) => <li key={k}>{bold(x)}</li>)}</ul> : b.kind === 'ol' ? <ol key={i} className="list-decimal pl-5 space-y-1.5 marker:text-leaf">{b.items.map((x, k) => <li key={k}>{bold(x)}</li>)}</ol> : <p key={i} className={b.kind === 'small' ? 'text-sm text-soft' : ''}>{bold(b.items[0])}</p>)}</div>
}

function Trace({ t, reasoning }) {
  const u = t.understood, c = t.control
  return (
    <details className="text-sm"><summary className="cursor-pointer text-leafdk font-semibold min-h-8 inline-flex items-center">How I got this answer</summary>
      <div className="mt-1 rounded-xl bg-mist p-3 space-y-2">
        {u && <p><b>Understanding.</b> Question type “{words(u.intent)}”, {Math.round(u.confidence * 100)}% confident, decided by: {u.decided_by}.{u.used_as && ` Used as an ${u.used_as}.`} {u.entities.length > 0 && <>Found: {u.entities.map((e) => `${e.text} → ${words(e.id)}${e.certainty < 1 ? ` (${Math.round(e.certainty * 100)}%)` : ''}`).join(', ')}.</>}</p>}
        {c && <p><b>Control strategy.</b> Action “{words(c.action)}”. {c.reason}{c.considered?.length > 1 && ` Also possible: ${c.considered.filter((x) => x.action !== c.action).map((x) => words(x.action)).join(', ')}.`}</p>}
        {reasoning && <div><b>Reasoning ({reasoning.type}).</b><ol className="list-decimal pl-5 mt-1">{reasoning.steps.map((s, i) => <li key={i}>{s}</li>)}</ol></div>}
        {t.certainty && <p><b>Certainty.</b> {t.certainty.map((x) => `${x.food}: name ${Math.round(x.name * 100)}% × amount ${Math.round(x.quantity * 100)}% = ${Math.round(x.combined * 100)}% (${x.note})`).join('; ')}.</p>}
      </div></details>
  )
}

/** The conversation and the message box. details: also show how each answer was found (lecturer version). */
export default function Chat({ chat, onAnswer, onShow, details = false }) {
  const { me, byId } = useApp(), [text, setText] = useState(''), box = useRef(), scroll = useRef(), last = useRef()
  const { msgs, busy, loading, error } = chat, empty = !msgs.length && !loading && !busy, tail = msgs.at(-1)
  useEffect(() => { // a new answer starts at the top of the view, so that it can be read from its first line
    const s = scroll.current; if (!s) return
    const a = tail?.role === 'assistant' && last.current; s.scrollTo({ top: a ? a.offsetTop - 70 : s.scrollHeight, behavior: 'smooth' })
  }, [tail, busy])
  useEffect(() => { box.current?.focus({ preventScroll: true }) }, [chat.id])
  useEffect(() => { const b = box.current; b.style.height = 'auto'; b.style.height = `${Math.min(b.scrollHeight, 180)}px` }, [text])
  const send = async (t) => { if (!t.trim() || busy) return; setText(''); try { const r = await chat.send(t); if (r) onAnswer?.(r) } catch { setText(t) } box.current?.focus() }
  const form = (
    <form className="w-full max-w-3xl mx-auto flex items-end gap-2 rounded-[26px] border border-line bg-white p-2 pl-5 shadow-[0_6px_24px_-12px_rgba(16,40,58,.35)] focus-within:border-leaf transition-colors" onSubmit={(e) => { e.preventDefault(); send(text) }}>
      <textarea ref={box} rows={1} aria-label="Your message" placeholder="Ask anything" maxLength={600} value={text} onChange={(e) => setText(e.target.value)} onKeyDown={(e) => { if (e.key === 'Enter' && !e.shiftKey && !e.nativeEvent.isComposing) { e.preventDefault(); send(text) } }} className="flex-1 resize-none bg-transparent py-2 leading-6 outline-none max-h-45" />
      <button aria-label="Send" disabled={busy || !text.trim()} className="grid place-items-center size-10 shrink-0 rounded-full bg-leaf text-white hover:bg-leafdk disabled:bg-line disabled:text-soft transition-colors"><ArrowUp size={20} /></button>
    </form>
  )
  return (
    <section aria-label="Chat" className="h-full min-h-0 flex flex-col bg-white">
      <div ref={scroll} className={`relative flex-1 min-h-0 overflow-auto px-4 sm:px-6 ${empty ? 'grid place-items-center' : ''}`} aria-live="polite">
        {empty ? <h1 className="rise text-2xl sm:text-3xl font-bold text-center pb-6">Hello {me.name.split(' ')[0]}! How can I help you today?</h1>
          : <div className="max-w-3xl mx-auto py-6 space-y-7">
            {msgs.map((m) => m.role === 'user' ? <div key={m.id} className="flex justify-end"><p className="rise bg-mist rounded-3xl px-5 py-2.5 max-w-[85%] break-words whitespace-pre-line">{m.text}</p></div>
              : <article key={m.id} ref={m === tail ? last : null} className="rise space-y-3">
                <Answer text={m.text} />
                {m.foods?.length > 0 && <div className="flex flex-wrap gap-1.5">{m.foods.filter((f) => byId[f]).map((f) => <span key={f} title={byId[f].name} className="bg-mist rounded-xl p-1.5"><Thumb id={f} size={48} /><span className="sr-only">{byId[f].name}</span></span>)}</div>}
                {details && m.open && <Link to={`/${m.open}`} className="btn-main">Open {m.open === 'planner' ? 'meal planner' : 'profile'}</Link>}
                {m.ask && m === tail && <div className="flex flex-wrap items-center gap-x-4 gap-y-2 pt-1"><p className="font-medium">{m.ask}</p><button className="btn-main rounded-full!" disabled={busy} onClick={() => send('Yes')}>Yes, explain</button></div>}
                {m.scene && !m.explain && m !== tail && <button aria-label={`Show again in 3D: ${m.scene.title}`} title="Show again in 3D" onClick={() => onShow?.(m.scene)} className="grid place-items-center size-9 -ml-2 rounded-lg text-soft hover:bg-mist hover:text-leafdk"><PersonStanding size={19} /></button>}
                {details && m.trace && <Trace t={m.trace} reasoning={m.reasoning} />}
              </article>)}
            {busy && <p role="status" className="flex gap-1.5 h-6 items-center"><span className="sr-only">Thinking…</span>{[0, 1, 2].map((k) => <i key={k} className="dot size-2 rounded-full bg-leaf" style={{ animationDelay: `${k * 0.16}s` }} />)}</p>}
          </div>}
        {loading && <p role="status" className="text-soft text-center py-10">Loading…</p>}
      </div>
      {error && <div className="px-4 pb-2 w-full max-w-3xl mx-auto"><Problem text={error} /></div>}
      <div className="px-3 sm:px-6 pb-3 sm:pb-5 pt-1 shrink-0">{form}</div>
    </section>
  )
}
