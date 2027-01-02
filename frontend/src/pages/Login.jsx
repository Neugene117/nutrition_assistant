import { useRef, useState } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { post } from '../api'
import { useApp } from '../store'
import { Brand, Problem } from '../components/ui'
import { Block, OUT, Writing } from '../components/motion'
import Spill from '../three/Spill'

export default function Login() {
  const { login } = useApp()
  const [mode, setMode] = useState('login'), [f, setF] = useState({ name: '', email: '', password: '' }), [err, setErr] = useState(''), [busy, setBusy] = useState(false)
  const reg = mode === 'register', head = useRef()
  const submit = async (e) => {
    e.preventDefault(); setBusy(true); setErr('')
    try { await login(await post(`/auth/${mode}`, reg ? f : { email: f.email, password: f.password })) } catch (x) { setErr(x.message); setBusy(false) }
  }
  const input = (k, label, type, auto, hint) => <div><label className="block font-bold" htmlFor={k}>{label}</label><input id={k} className="line-field" type={type} required autoComplete={auto} minLength={k === 'password' && reg ? 8 : undefined} value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })} />{hint && <p className="text-[.95rem] text-soft mt-1.5">{hint}</p>}</div>
  return (
    <div className="paper min-h-dvh lg:grid lg:grid-cols-[minmax(0,1fr)_minmax(390px,30rem)] overflow-x-clip">
      <section className="relative h-[54dvh] min-h-90 lg:h-dvh lg:sticky lg:top-0 overflow-hidden">
        <Block of={head} lines={['See what your', 'food does for', 'your body']} max={220} className="absolute left-5 right-5 top-5 sm:left-10 sm:right-10 sm:top-9 lg:right-auto lg:w-[min(74%,58rem)]" />
        <Spill under={head} />
      </section>
      <motion.section initial={{ x: 70, opacity: 0 }} animate={{ x: 0, opacity: 1 }} transition={{ duration: 0.9, ease: OUT }} className="sheet relative grid content-center px-6 sm:px-12 py-10 lg:my-6 lg:mr-6">
        <form onSubmit={submit} className="w-full max-w-sm mx-auto">
          <Brand />
          <div className="bar-rule mt-9" />
          <h2 className="text-[2.5rem]! font-extrabold! tracking-[-.04em]! leading-none! mt-4">{reg ? 'Create your account' : 'Log in'}</h2>
          <div className="mt-7 space-y-6">
            {err && <Problem text={err} />}
            <AnimatePresence initial={false}>{reg && <motion.div key="name" initial={{ height: 0, opacity: 0 }} animate={{ height: 'auto', opacity: 1 }} exit={{ height: 0, opacity: 0 }} transition={{ duration: 0.42, ease: OUT }} className="overflow-hidden">{input('name', 'Name', 'text', 'name')}</motion.div>}</AnimatePresence>
            {input('email', 'Email', 'email', 'email')}{input('password', 'Password', 'password', reg ? 'new-password' : 'current-password', reg && 'At least 8 characters')}
          </div>
          <button className="btn-main w-full min-h-14! text-[1.1rem] mt-9" disabled={busy}>{busy ? <><span className="sr-only">Please wait…</span><Writing label="" className="invert w-16!" /></> : reg ? 'Create account' : 'Log in'}</button>
          <p className="text-soft mt-5">{reg ? 'Already have an account?' : 'New here?'} <button type="button" onClick={() => { setMode(reg ? 'login' : 'register'); setErr('') }} className="link text-ink min-h-11">{reg ? 'Log in' : 'Create an account'}</button></p>
          <a href="/credits" className="inline-block mt-6 text-[.9rem] text-soft underline-offset-4 hover:underline">3D model credits</a>
        </form>
      </motion.section>
    </div>
  )
}
