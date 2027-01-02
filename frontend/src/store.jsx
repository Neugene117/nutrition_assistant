import { createContext, useCallback, useContext, useEffect, useMemo, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { api, setOnExpired, token } from './api'

const Ctx = createContext(null)
export const useApp = () => useContext(Ctx)

export function AppProvider({ children }) {
  const [me, setMe] = useState(null)
  const [foods, setFoods] = useState([])
  const [ready, setReady] = useState(false)
  const [error, setError] = useState('')
  const [toast, setToast] = useState(null)

  const load = useCallback(async () => {
    if (!token.get()) { setMe(null); setReady(true); return }
    try {
      const [m, f] = await Promise.all([api('/me'), api('/foods')])
      setMe(m); setFoods(f); setError('')
    } catch (e) { if (token.get()) setError(e.message) } finally { setReady(true) }
  }, [])
  useEffect(() => { setOnExpired(() => setMe(null)); load() }, [load])
  useEffect(() => { if (!toast) return; const t = setTimeout(() => setToast(null), 4200); return () => clearTimeout(t) }, [toast])

  const say = useCallback((text, bad = false) => setToast({ text, bad, id: Date.now() }), [])
  const byId = useMemo(() => Object.fromEntries(foods.map((f) => [f.id, f])), [foods])
  const login = useCallback(async (s) => { token.set(s.token); await load() }, [load])
  const logout = useCallback(async () => { try { await api('/auth/logout', { method: 'POST' }) } catch { /* already out */ } token.set(null); setMe(null) }, [])
  const value = { me, setMe, foods, byId, ready, error, reload: load, say, login, logout }
  return (
    <Ctx.Provider value={value}>
      {children}
      <div aria-live="polite" className="fixed inset-x-4 bottom-20 lg:bottom-6 z-50 flex justify-center pointer-events-none">
        <AnimatePresence mode="wait">{toast && <motion.p key={toast.id} initial={{ y: 40, opacity: 0 }} animate={{ y: 0, opacity: 1 }} exit={{ y: 24, opacity: 0, transition: { duration: 0.16 } }} transition={{ type: 'spring', stiffness: 420, damping: 32 }} className={`px-5 py-3.5 font-semibold text-white shadow-sheet max-w-lg ${toast.bad ? 'bg-tomato' : 'bg-ink'}`}>{toast.text}</motion.p>}</AnimatePresence>
      </div>
    </Ctx.Provider>
  )
}

/** Loads data for a page. Returns data, error, loading flag and a reload function. */
export function useLoad(fn, deps) {
  const [s, set] = useState({ data: null, error: '', loading: true })
  const run = useCallback(async () => {
    set((x) => ({ ...x, loading: true, error: '' }))
    try { const data = await fn(); set({ data, error: '', loading: false }) } catch (e) { set({ data: null, error: e.message, loading: false }) }
  }, deps) // eslint-disable-line react-hooks/exhaustive-deps
  useEffect(() => { run() }, [run])
  return { ...s, reload: run, setData: (data) => set({ data, error: '', loading: false }) }
}
