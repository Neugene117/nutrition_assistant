import { lazy, Suspense } from 'react'
import Workspace from './chat/Workspace'
import { Loading, Problem } from './components/ui'
import { useApp } from './store'

const Login = lazy(() => import('./pages/Login'))

/** The whole app for normal users: conversations, the chat and the 3D body. */
export default function Simple() {
  const { me, ready, error, reload, logout } = useApp()
  if (!ready) return <Loading full />
  if (error) return <div className="p-8 max-w-xl mx-auto"><Problem text={error} retry={reload} /></div>
  if (!me) return <Suspense fallback={<Loading full />}><Login /></Suspense>
  return <Workspace key={me.id} logout={logout} />
}
