import { lazy, Suspense, useEffect, useState } from 'react'
import { Navigate, NavLink, Route, Routes, useLocation } from 'react-router-dom'
import { Apple, Bot, BrainCircuit, CalendarCheck, ChefHat, LayoutDashboard, LogOut, Menu, MessageCircle, PersonStanding, UserRound, X } from 'lucide-react'
import { useApp } from './store'
import { Loading, Problem } from './components/ui'

const pages = [
  ['/', 'Dashboard', LayoutDashboard, lazy(() => import('./pages/Dashboard'))],
  ['/foods', 'Food explorer', Apple, lazy(() => import('./pages/Foods'))],
  ['/body', '3D body', PersonStanding, lazy(() => import('./pages/Body'))],
  ['/assistant', 'AI assistant', MessageCircle, lazy(() => import('./pages/Assistant'))],
  ['/planner', 'Meal planner', ChefHat, lazy(() => import('./pages/Planner'))],
  ['/tracker', 'Meal tracker', CalendarCheck, lazy(() => import('./pages/Tracker'))],
  ['/robot', 'Kitchen robot', Bot, lazy(() => import('./pages/Robot'))],
  ['/lab', 'AI lab', BrainCircuit, lazy(() => import('./pages/Lab'))],
  ['/profile', 'Profile', UserRound, lazy(() => import('./pages/Profile'))],
]
const Login = lazy(() => import('./pages/Login'))
const Render = import.meta.env.DEV ? lazy(() => import('./pages/Render')) : null

function Nav({ onPick }) {
  return (
    <nav aria-label="Main" className="flex flex-col gap-1">
      {pages.map(([to, label, Icon]) => (
        <NavLink key={to} to={to} end={to === '/'} onClick={onPick}
          className={({ isActive }) => `flex items-center gap-3 rounded-xl px-3 min-h-11 font-medium transition-colors ${isActive ? 'bg-white text-ink' : 'text-white/80 hover:bg-white/10 hover:text-white'}`}>
          <Icon size={19} aria-hidden /> {label}
        </NavLink>
      ))}
    </nav>
  )
}

export default function App() {
  const { me, ready, error, reload, logout } = useApp()
  const [open, setOpen] = useState(false)
  const loc = useLocation()
  useEffect(() => { window.scrollTo(0, 0) }, [loc.pathname])
  if (Render && loc.pathname.startsWith('/render')) return <Suspense><Render /></Suspense>
  if (!ready) return <Loading full />
  if (error) return <div className="p-8 max-w-xl mx-auto"><Problem text={error} retry={reload} /></div>
  if (!me) return <Suspense fallback={<Loading full />}><Login /></Suspense>
  const brand = <span className="flex items-center gap-2.5 font-display font-bold text-lg text-white"><img src="/thumbs/apple.webp" alt="" className="w-9 h-9" />Nutrition Assistant</span>
  return (
    <div className="lg:grid lg:grid-cols-[232px_1fr] min-h-dvh">
      <aside className="hidden lg:flex flex-col gap-6 bg-deep p-4 sticky top-0 h-dvh">
        {brand}<Nav />
        <button onClick={logout} className="mt-auto flex items-center gap-3 px-3 min-h-11 rounded-xl text-white/80 hover:bg-white/10"><LogOut size={19} aria-hidden /> Log out</button>
      </aside>
      <header className="lg:hidden sticky top-0 z-40 bg-deep px-4 h-15 flex items-center justify-between">
        {brand}<button aria-label={open ? 'Close menu' : 'Open menu'} aria-expanded={open} onClick={() => setOpen(!open)} className="text-white w-11 h-11 grid place-items-center">{open ? <X /> : <Menu />}</button>
      </header>
      {open && <div className="lg:hidden fixed inset-0 top-15 z-40 bg-deep p-4 overflow-auto"><Nav onPick={() => setOpen(false)} /><button onClick={logout} className="mt-2 flex items-center gap-3 px-3 min-h-11 text-white/80"><LogOut size={19} aria-hidden /> Log out</button></div>}
      <main className="p-4 sm:p-6 lg:p-8 max-w-[1400px] w-full min-w-0 mx-auto">
        <Suspense fallback={<Loading />}>
          <Routes>
            {pages.map(([to, , , Page]) => <Route key={to} path={to} element={<Page />} />)}
            <Route path="*" element={<Navigate to="/" replace />} />
          </Routes>
        </Suspense>
      </main>
    </div>
  )
}
