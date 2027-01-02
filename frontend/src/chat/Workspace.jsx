import { useCallback, useEffect, useRef, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Menu, X } from 'lucide-react'
import { OUT } from '../components/motion'
import { tone } from '../components/tone'
import { useChat } from './useChat'
import { useTour } from './useTour'
import Chat, { SHELF } from './Chat'
import Sidebar from './Sidebar'
import BodyPanel from './BodyPanel'

/** Conversations on the left, the sheet with the chat in the middle, the 3D body on the right. */
export default function Workspace({ full = false, logout }) {
  const chat = useChat({ simple: !full }), [scene, setScene] = useState(null), [menu, setMenu] = useState(false), tour = useTour(scene), begin = useRef(false)
  const [food, setFood] = useState(() => SHELF[new Date().getDate() % 7]) // the food on the table before anything was asked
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
  useEffect(() => { if (!menu) return; const f = (e) => e.key === 'Escape' && setMenu(false); window.addEventListener('keydown', f); return () => window.removeEventListener('keydown', f) }, [menu])
  return (
    <div style={{ '--tone': tone(scene?.subject?.color) }} className={`paper-plain relative grid min-h-0 overflow-hidden transition-[grid-template-rows] duration-700 ease-inout ${tour.playing ? 'grid-rows-[auto_66dvh_minmax(0,1fr)]' : 'grid-rows-[auto_40dvh_minmax(0,1fr)]'} md:grid-rows-1 md:grid-cols-[232px_minmax(0,1fr)_minmax(320px,40%)] ${full ? 'h-[calc(100dvh-60px)] lg:h-dvh' : 'h-dvh'}`}>
      <div className="md:hidden flex items-center gap-1 px-1.5 h-13"><button aria-label="Open conversations" aria-expanded={menu} onClick={() => setMenu(true)} className="grid place-items-center size-11"><Menu size={23} /></button><span className="font-bold truncate">{chat.list?.find((c) => c.id === chat.id)?.title ?? 'Nutrition Assistant'}</span></div>
      <div className="hidden md:block min-h-0"><Sidebar chat={chat} brand={!full} logout={logout} /></div>
      <AnimatePresence>{menu && <div className="md:hidden fixed inset-0 z-50 flex">
        <motion.div className="paper-plain w-[min(310px,84vw)] h-full relative z-10 shadow-sheet" initial={{ x: '-102%' }} animate={{ x: 0 }} exit={{ x: '-102%' }} transition={{ duration: 0.42, ease: OUT }}><Sidebar chat={chat} brand={!full} logout={logout} onPick={() => setMenu(false)} /></motion.div>
        <motion.button aria-label="Close conversations" className="absolute inset-0 bg-[#16323f]/55 text-white flex justify-end p-3" initial={{ opacity: 0 }} animate={{ opacity: 1 }} exit={{ opacity: 0 }} onClick={() => setMenu(false)}><X size={26} /></motion.button>
      </div>}</AnimatePresence>
      <BodyPanel scene={scene} tour={tour} food={food} className="md:order-3" />
      <main className="sheet relative z-10 min-h-0 md:order-2"><Chat chat={chat} onAnswer={onAnswer} onShow={(s) => { tour.stop(); setScene(s) }} onPeek={setFood} details={full} /></main>
    </div>
  )
}
