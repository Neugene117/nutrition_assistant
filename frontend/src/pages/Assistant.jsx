import { useEffect, useImperativeHandle, useRef, useState } from 'react'
import { Link, useNavigate } from 'react-router-dom'
import { Send, Trash2 } from 'lucide-react'
import { api, del, localDay, post } from '../api'
import { useApp } from '../store'
import { Problem, Thumb, Title } from '../components/ui'

const START = ['What nutrients are found in bananas?', 'What are the benefits of eating beans?', 'I ate 2 eggs and a cup of rice for lunch', 'Which foods can I combine to create a balanced meal?', 'What nutrients did I consume today?', 'What happens when the body does not receive enough iron?']
const words = (s) => String(s).replaceAll('_', ' ')

function Trace({ t, reasoning }) {
  const u = t.understood, c = t.control
  return (
    <details className="mt-2 text-sm"><summary className="cursor-pointer text-leafdk font-semibold min-h-8 flex items-center">How I got this answer</summary>
      <div className="mt-1 rounded-xl bg-mist p-3 space-y-2">
        {u && <p><b>Understanding.</b> Intent “{words(u.repaired_to ?? u.intent)}”, {Math.round(u.confidence * 100)}% confident.{u.used_as && ` Used as an ${u.used_as}.`} {u.entities.length > 0 && <>Found: {u.entities.map((e) => `${e.text} → ${words(e.id)}${e.certainty < 1 ? ` (${Math.round(e.certainty * 100)}%)` : ''}`).join(', ')}.</>}</p>}
        {c && <p><b>Control strategy.</b> Action “{words(c.action)}”. {c.reason}{c.considered?.length > 1 && ` Also possible: ${c.considered.filter((x) => x.action !== c.action).map((x) => words(x.action)).join(', ')}.`}</p>}
        {reasoning && <div><b>Reasoning ({reasoning.type}).</b><ol className="list-decimal pl-5 mt-1">{reasoning.steps.map((s, i) => <li key={i}>{s}</li>)}</ol></div>}
        {t.certainty && <p><b>Certainty.</b> {t.certainty.map((x) => `${x.food}: name ${Math.round(x.name * 100)}% × amount ${Math.round(x.quantity * 100)}% = ${Math.round(x.combined * 100)}% (${x.note})`).join('; ')}.</p>}
      </div></details>
  )
}

/** simple: shown beside the 3D body, without links to other pages. */
export default function Assistant({ simple = false, onAnswer, askRef }) {
  const { me, byId } = useApp(), go = useNavigate()
  const [msgs, setMsgs] = useState(null), [text, setText] = useState(''), [busy, setBusy] = useState(false), [err, setErr] = useState('')
  const end = useRef(), input = useRef()
  useEffect(() => { api('/assistant/history').then(setMsgs).catch((e) => { setErr(e.message); setMsgs([]) }) }, [])
  useEffect(() => { end.current?.scrollIntoView({ block: 'end', behavior: 'smooth' }) }, [msgs, busy])
  const send = async (t) => {
    t = t.trim(); if (!t || busy) return
    setText(''); setErr(''); setBusy(true); setMsgs((m) => [...m, { id: `u${Date.now()}`, role: 'user', text: t }])
    try { const r = await post('/assistant/chat', { text: t, day: localDay(), hour: new Date().getHours(), simple }); onAnswer?.(r); setMsgs((m) => [...m, { ...r, role: 'assistant' }]) } catch (e) { setErr(e.message); setText(t) } finally { setBusy(false); input.current?.focus() }
  }
  useImperativeHandle(askRef, () => ({ ask: send }))
  const last = msgs?.at(-1)
  return (
    <div className={`flex flex-col ${simple ? 'h-full min-h-0' : 'h-[calc(100dvh-92px)] sm:h-[calc(100dvh-108px)] lg:h-[calc(100dvh-64px)]'}`}>
      {!simple && <Title right={msgs?.length > 0 && <button className="btn-ghost" onClick={async () => { await del('/assistant/history'); setMsgs([]) }}><Trash2 size={16} aria-hidden />Clear chat</button>}>AI assistant</Title>}
      <div className="card flex-1 min-h-0 flex flex-col p-0!">
        <div className="flex-1 overflow-auto p-4 sm:p-6 space-y-4" aria-live="polite">
          {msgs?.length === 0 && <div className="max-w-2xl"><p className="text-lg">Hello {me.name.split(' ')[0]}. Ask about food and nutrients, or tell me what you ate.</p><div className="flex flex-wrap gap-2 mt-4">{START.map((s) => <button key={s} className="chip min-h-11 text-left" onClick={() => send(s)}>{s}</button>)}</div></div>}
          {msgs?.map((m) => m.role === 'user' ? <div key={m.id} className="flex justify-end"><p className="rise bg-deep text-white rounded-2xl rounded-br-md px-4 py-2.5 max-w-[85%] break-words">{m.text}</p></div> : (
            <div key={m.id} className="rise max-w-[min(46rem,96%)]"><div className="rounded-2xl rounded-bl-md bg-leaflt px-4 py-3"><p className="whitespace-pre-line break-words">{m.text}</p>
              {m.foods?.length > 0 && <div className="flex flex-wrap gap-2 mt-3">{m.foods.filter((f) => byId[f]).map((f) => simple ? <span key={f} title={byId[f].name} className="bg-white rounded-xl p-1.5"><Thumb id={f} size={54} /><span className="sr-only">{byId[f].name}</span></span> : <button key={f} onClick={() => go(`/foods?food=${f}`)} title={`Open ${byId[f].name} in 3D`} className="bg-white rounded-xl p-1.5 hover:ring-2 ring-leaf"><Thumb id={f} size={54} /><span className="sr-only">Open {byId[f].name}</span></button>)}</div>}
              {!simple && m.open && <Link to={`/${m.open}`} className="btn-main mt-3">Open {m.open === 'planner' ? 'meal planner' : 'profile'}</Link>}</div>
              {m.trace && <Trace t={m.trace} reasoning={m.reasoning} />}
              {m === last && m.chips?.length > 0 && <div className="flex flex-wrap gap-2 mt-2">{m.chips.map((c) => <button key={c} className="chip min-h-11" onClick={() => send(c)}>{c}</button>)}</div>}
            </div>))}
          {busy && <p className="text-soft" role="status">Thinking…</p>}{err && <Problem text={err} />}<div ref={end} />
        </div>
        <form className="border-t border-line p-3 flex gap-2" onSubmit={(e) => { e.preventDefault(); send(text) }}><input ref={input} className="field flex-1" aria-label="Your message" maxLength={600} placeholder="For example: I ate 150 g of beans and rice" value={text} onChange={(e) => setText(e.target.value)} /><button className="btn-main" aria-label="Send" disabled={busy || !text.trim()}><Send size={18} /></button></form>
      </div>
      <p className="text-sm text-soft mt-2">General education only, not medical advice.</p>
    </div>
  )
}
