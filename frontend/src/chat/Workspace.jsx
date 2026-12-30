import { useCallback, useEffect, useRef, useState } from 'react'
import { Menu, X } from 'lucide-react'
import { useChat } from './useChat'
import { useTour } from './useTour'
import Chat from './Chat'
import Sidebar from './Sidebar'
import BodyPanel from './BodyPanel'

/** Conversations on the left, the chat in the middle, the 3D body on the right. */
export default function Workspace({ full = false, logout }) {
  const chat = useChat({ simple: !full }), [scene, setScene] = useState(null), [menu, setMenu] = useState(false), tour = useTour(scene), begin = useRef(false)
  // an opened conversation shows its last 3D scene again; a new one starts with the quiet figure
  const shown = useRef()
  useEffect(() => {
    if (shown.current === chat.id && chat.msgs.length) return
    if (chat.busy) return
    if (!chat.msgs.length) { setScene(null); shown.current = null; return }
    shown.current = chat.id; setScene(chat.msgs.findLast((m) => m.scene)?.scene ?? null)
  }, [chat.id, chat.msgs, chat.busy])
  const onAnswer = useCallback((r) => {
    shown.current = r.conversation_id
    if (r.explain) { begin.current = true; setScene({ ...r.scene }) } else { tour.stop(); if (r.scene) setScene(r.scene) }
  }, [tour])
  useEffect(() => { if (begin.current && scene) { begin.current = false; tour.start() } }, [scene]) // eslint-disable-line react-hooks/exhaustive-deps
  return (
    <div className={`relative grid min-h-0 overflow-hidden grid-rows-[auto_38dvh_minmax(0,1fr)] md:grid-rows-1 md:grid-cols-[250px_minmax(0,1fr)_minmax(300px,38%)] ${full ? 'h-[calc(100dvh-92px)] sm:h-[calc(100dvh-108px)] lg:h-[calc(100dvh-64px)] rounded-2xl border border-line' : 'h-dvh'}`}>
      <div className="md:hidden flex items-center gap-2 bg-deep text-white px-2 h-13"><button aria-label="Open conversations" aria-expanded={menu} onClick={() => setMenu(true)} className="grid place-items-center size-11"><Menu size={22} /></button><span className="font-display font-bold truncate">{chat.list?.find((c) => c.id === chat.id)?.title ?? 'Nutrition Assistant'}</span></div>
      <div className="hidden md:block min-h-0"><Sidebar chat={chat} brand={!full} logout={logout} /></div>
      {menu && <div className="md:hidden fixed inset-0 z-50 flex"><div className="w-[min(300px,84vw)] h-full"><Sidebar chat={chat} brand={!full} logout={logout} onPick={() => setMenu(false)} /></div><button aria-label="Close conversations" className="flex-1 bg-black/50 text-white grid justify-start p-3" onClick={() => setMenu(false)}><X /></button></div>}
      <BodyPanel scene={scene} tour={tour} className="md:order-3" />
      <div className="min-h-0 md:order-2"><Chat chat={chat} onAnswer={onAnswer} onShow={(s) => { tour.stop(); setScene(s) }} details={full} /></div>
    </div>
  )
}
