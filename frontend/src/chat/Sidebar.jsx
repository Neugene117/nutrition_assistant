import { useState } from 'react'
import { Check, LogOut, Pencil, SquarePen, Trash2, X } from 'lucide-react'

function Row({ c, open, chat, onPick }) {
  const [mode, setMode] = useState(''), [title, setTitle] = useState(c.title)
  const act = 'grid place-items-center size-9 rounded-lg hover:bg-white/12'
  const save = () => { const t = title.trim(); if (t && t !== c.title) chat.rename(c.id, t); setMode('') }
  if (mode === 'name') return <li><form className="flex items-center gap-1 rounded-xl bg-white/10 pl-1" onSubmit={(e) => { e.preventDefault(); save() }}><input autoFocus aria-label="Conversation name" className="min-w-0 flex-1 bg-transparent px-2 h-10 outline-none" maxLength={80} value={title} onChange={(e) => setTitle(e.target.value)} onKeyDown={(e) => e.key === 'Escape' && setMode('')} /><button aria-label="Save name" className={act}><Check size={16} /></button></form></li>
  if (mode === 'delete') return <li className="flex items-center gap-1 rounded-xl bg-white/10 pl-3"><span className="flex-1 truncate">Delete this chat?</span><button aria-label="Yes, delete" className={`${act} text-orange-300`} onClick={() => chat.remove(c.id)}><Check size={16} /></button><button aria-label="Keep it" className={act} onClick={() => setMode('')}><X size={16} /></button></li>
  return (
    <li className={`group flex items-center rounded-xl ${open ? 'bg-white/14' : 'hover:bg-white/7'}`}>
      <button aria-current={open ? 'page' : undefined} className="flex-1 min-w-0 text-left truncate px-3 h-10" onClick={() => { chat.open(c.id); onPick?.() }}>{c.title}</button>
      <span className={`flex ${open ? 'pr-0.5' : 'w-0 overflow-hidden group-hover:w-auto group-focus-within:w-auto'}`}><button aria-label={`Rename ${c.title}`} className={act} onClick={() => { setTitle(c.title); setMode('name') }}><Pencil size={15} /></button><button aria-label={`Delete ${c.title}`} className={act} onClick={() => setMode('delete')}><Trash2 size={15} /></button></span>
    </li>
  )
}
function groups(list) {
  const day = new Date().setHours(0, 0, 0, 0), g = [['Today', 0], ['Last 7 days', 7], ['Older', Infinity]].map(([n, d]) => [n, d, []])
  for (const c of list) { const age = (day - new Date(c.updated_at).setHours(0, 0, 0, 0)) / 864e5; g.find((x) => age <= x[1])[2].push(c) }
  return g.filter((x) => x[2].length)
}

/** Saved conversations. */
export default function Sidebar({ chat, brand, onPick, logout }) {
  return (
    <nav aria-label="Conversations" className="h-full flex flex-col bg-deep text-white/90 text-[15px]">
      {brand && <div className="px-4 h-15 flex items-center gap-2.5 font-display font-bold text-lg text-white shrink-0"><img src="/thumbs/carrot.webp" alt="" className="size-8 object-contain" />Nutrition Assistant</div>}
      <div className="px-2.5 pt-2.5"><button className="w-full flex items-center gap-3 rounded-xl px-3 h-11 font-semibold text-white bg-white/8 hover:bg-white/15 transition-colors" onClick={() => { chat.create(); onPick?.() }}><SquarePen size={18} aria-hidden />Create new</button></div>
      <div className="flex-1 min-h-0 overflow-auto px-2.5 py-3 space-y-4">{groups(chat.list ?? []).map(([name, , cs]) => <section key={name}><h2 className="px-3 pb-1 text-sm font-medium text-white/50">{name}</h2><ul className="space-y-0.5">{cs.map((c) => <Row key={c.id} c={c} open={c.id === chat.id} chat={chat} onPick={onPick} />)}</ul></section>)}</div>
      {logout && <div className="p-2.5 border-t border-white/10"><button onClick={logout} className="w-full flex items-center gap-3 rounded-xl px-3 h-11 hover:bg-white/10"><LogOut size={18} aria-hidden />Log out</button></div>}
    </nav>
  )
}
