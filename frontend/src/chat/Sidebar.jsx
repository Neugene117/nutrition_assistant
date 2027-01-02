import { useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Check, LogOut, Pencil, Plus, Trash2, X } from 'lucide-react'
import { Brand } from '../components/ui'
import { OUT, SPRING } from '../components/motion'

const act = 'grid place-items-center size-9 text-ink/70 hover:text-ink transition-colors'
function Row({ c, open, chat, onPick }) {
  const [mode, setMode] = useState(''), [title, setTitle] = useState(c.title)
  const save = () => { const t = title.trim(); if (t && t !== c.title) chat.rename(c.id, t); setMode('') }
  return (
    <motion.li layout="position" initial={{ opacity: 0, x: -18 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -40, transition: { duration: 0.2 } }} transition={{ duration: 0.45, ease: OUT, layout: SPRING }} className={`group relative flex items-center ${open ? 'font-bold' : ''}`}>
      {open && <motion.i layoutId="open-chat" className="absolute inset-0 bg-white shadow-[0_1px_2px_rgb(30_60_75/.18)]" transition={SPRING} />}
      {mode === 'name' ? <form className="relative flex flex-1 items-center bg-white pl-1 font-normal shadow-[inset_0_0_0_2px_#000]" onSubmit={(e) => { e.preventDefault(); save() }}><input autoFocus aria-label="Conversation name" className="min-w-0 flex-1 bg-transparent px-2 h-11 outline-none" maxLength={80} value={title} onChange={(e) => setTitle(e.target.value)} onKeyDown={(e) => e.key === 'Escape' && setMode('')} /><button aria-label="Save name" className={act}><Check size={17} /></button></form>
        : mode === 'delete' ? <div className="relative flex flex-1 items-center bg-tomatolt pl-3 h-11 font-medium text-tomato"><span className="flex-1 truncate">Delete this chat?</span><button aria-label="Yes, delete" className={`${act} text-tomato!`} onClick={() => chat.remove(c.id)}><Check size={18} /></button><button aria-label="Keep it" className={act} onClick={() => setMode('')}><X size={18} /></button></div>
          : <><button aria-current={open ? 'page' : undefined} className="relative flex-1 min-w-0 text-left truncate px-3 h-11 underline-offset-4 decoration-[1.5px] group-hover:underline aria-[current]:no-underline" onClick={() => { chat.open(c.id); onPick?.() }}>{short(c.title)}</button>
            <span className={`relative flex ${open ? '' : 'w-0 overflow-hidden group-hover:w-auto group-focus-within:w-auto'}`}><button aria-label={`Rename ${c.title}`} className={act} onClick={() => { setTitle(c.title); setMode('name') }}><Pencil size={15} /></button><button aria-label={`Delete ${c.title}`} className={act} onClick={() => setMode('delete')}><Trash2 size={15} /></button></span></>}
    </motion.li>
  )
}
/** Questions that begin alike are easier to find by their subject. */
const short = (t) => { const m = t.match(/^(what|which) (?:are|is|does|do) (?:the )?(benefits? of )?(.+?)\??$/i); return m && m[2] ? `Benefits of ${m[3]}` : t }
function groups(list) {
  const day = new Date().setHours(0, 0, 0, 0), g = [['Today', 0], ['Last 7 days', 7], ['Older', Infinity]].map(([n, d]) => [n, d, []])
  for (const c of list) { const age = (day - new Date(c.updated_at).setHours(0, 0, 0, 0)) / 864e5; g.find((x) => age <= x[1])[2].push(c) }
  return g.filter((x) => x[2].length)
}

/** Saved conversations, written on the studio paper itself. */
export default function Sidebar({ chat, brand, onPick, logout }) {
  return (
    <nav aria-label="Conversations" className="h-full flex flex-col text-[.96rem]">
      {brand && <div className="px-5 h-19 flex items-center shrink-0"><Brand /></div>}
      <div className={`px-3 ${brand ? '' : 'pt-4'}`}><button className="btn-main w-full justify-start! px-3.5!" onClick={() => { chat.create(); onPick?.() }}><Plus size={19} strokeWidth={2.4} aria-hidden />Create new</button></div>
      <div className="flex-1 min-h-0 overflow-auto px-3 py-6 space-y-6">{groups(chat.list ?? []).map(([name, , cs]) => <section key={name}><h2 className="mx-3 mb-1 pb-1.5 text-[.9rem]! font-medium! tracking-normal! border-b-[1.5px] border-ink">{name}</h2><ul><AnimatePresence initial={false}>{cs.map((c) => <Row key={c.id} c={c} open={c.id === chat.id} chat={chat} onPick={onPick} />)}</AnimatePresence></ul></section>)}</div>
      {logout && <div className="p-3"><button onClick={logout} className="w-full flex items-center gap-2.5 px-3 h-11 underline-offset-4 hover:underline"><LogOut size={17} aria-hidden />Log out</button></div>}
    </nav>
  )
}
