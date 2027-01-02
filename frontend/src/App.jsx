import { lazy, Suspense, useEffect, useState } from 'react'
import { Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { AnimatePresence, motion } from 'motion/react'
import { Menu, X } from 'lucide-react'
import { useApp } from './store'
import { Brand, Loading, Problem } from './components/ui'
import { OUT, SPRING } from './components/motion'

const pages = [
  ['My day', [
    ['/', 'Dashboard', lazy(() => import('./pages/Dashboard'))],
    ['/tracker', 'Meal tracker', lazy(() => import('./pages/Tracker'))],
    ['/planner', 'Meal planner', lazy(() => import('./pages/Planner'))],
  ]],
  ['Learn', [
    ['/assistant', 'AI assistant', lazy(() => import('./pages/Assistant'))],
    ['/foods', 'Food explorer', lazy(() => import('./pages/Foods'))],
    ['/body', '3D body', lazy(() => import('./pages/Body'))],
  ]],
  ['Course topics', [
    ['/lab', 'AI lab', lazy(() => import('./pages/Lab'))],
    ['/robot', 'Kitchen robot', lazy(() => import('./pages/Robot'))],
  ]],
]
const Profile = lazy(() => import('./pages/Profile')), Login = lazy(() => import('./pages/Login'))
const Render = import.meta.env.DEV ? lazy(() => import('./pages/Render')) : null

function Item({ to, label, onPick, id }) {
  return <NavLink to={to} end={to === '/'} onClick={onPick} viewTransition className={({ isActive }) => `relative flex items-center px-3 min-h-11 ${isActive ? 'font-bold' : 'underline-offset-4 decoration-[1.5px] hover:underline'}`}>{({ isActive }) => <>{isActive && <motion.i layoutId={`page-${id}`} className="absolute inset-0 bg-white shadow-[0_1px_2px_rgb(30_60_75/.18)]" transition={SPRING} />}<span className="relative">{label}</span></>}</NavLink>
}
function Nav({ onPick, logout, id }) {
  return (
    <>
      <nav aria-label="Main" className="space-y-7">
        {pages.map(([group, list]) => <div key={group}><p className="mx-3 mb-1 pb-1.5 text-[.9rem] font-medium border-b-[1.5px] border-ink">{group}</p><ul>{list.map(([to, label]) => <li key={to}><Item {...{ to, label, onPick, id }} /></li>)}</ul></div>)}
        <Item to="/profile" label="Profile" onPick={onPick} id={id} />
      </nav>
      <button onClick={logout} className="mt-auto text-left px-3 min-h-11 underline-offset-4 hover:underline">Log out</button>
    </>
  )
}

/** The full version: every page on a white sheet, the menu on the blue studio paper around it. */
export default function App() {
  const { me, ready, error, reload, logout } = useApp()
  const [open, setOpen] = useState(false)
  const loc = useLocation(), wide = ['/assistant', '/foods', '/robot', '/body'].includes(loc.pathname), bare = loc.pathname === '/assistant'
  useEffect(() => { window.scrollTo(0, 0) }, [loc.pathname])
  if (Render && loc.pathname.startsWith('/render')) return <Suspense><Render /></Suspense>
  if (!ready) return <Loading full />
  if (error) return <div className="p-8 max-w-xl mx-auto"><Problem text={error} retry={reload} /></div>
  if (!me) return <Suspense fallback={<Loading full />}><Login /></Suspense>
  return (
    <div className="paper-plain lg:grid lg:grid-cols-[232px_minmax(0,1fr)] min-h-dvh">
      <aside className="hidden lg:flex flex-col px-3 pb-3 sticky top-0 h-dvh overflow-auto text-[.98rem]">
        <div className="h-21 px-2.5 flex items-center shrink-0"><Brand /></div><Nav logout={logout} id="wide" />
      </aside>
      <header className="lg:hidden sticky top-0 z-40 paper-plain pl-4 pr-1.5 h-15 flex items-center justify-between">
        <Brand /><button aria-label={open ? 'Close menu' : 'Open menu'} aria-expanded={open} onClick={() => setOpen(!open)} className="size-11 grid place-items-center">{open ? <X /> : <Menu />}</button>
      </header>
      <AnimatePresence>{open && <motion.div key="menu" initial={{ clipPath: 'inset(0 0 100% 0)' }} animate={{ clipPath: 'inset(0 0 0% 0)' }} exit={{ clipPath: 'inset(0 0 100% 0)' }} transition={{ duration: 0.45, ease: OUT }} className="lg:hidden fixed inset-0 top-15 z-40 bg-sky p-4 pt-6 overflow-auto flex flex-col gap-6 text-lg"><Nav onPick={() => setOpen(false)} logout={logout} id="phone" /></motion.div>}</AnimatePresence>
      <main className={`min-w-0 ${bare ? '' : `sheet ${wide ? '' : 'px-5 py-9 sm:px-10 lg:px-14 lg:py-14'}`}`}>
        <div className={bare || wide ? '' : 'max-w-[1240px]'}>
          <Suspense fallback={<Loading />}>
            <Routes>
              {pages.flatMap((g) => g[1]).map(([to, , Page]) => <Route key={to} path={to} element={<Page />} />)}
              <Route path="/profile" element={<Profile />} />
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </Suspense>
        </div>
      </main>
    </div>
  )
}
