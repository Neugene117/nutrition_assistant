import { useState } from 'react'
import { Float, OrbitControls } from '@react-three/drei'
import Stage from '../three/Stage'
import FoodModel from '../three/FoodModel'
import { post } from '../api'
import { useApp } from '../store'
import { Problem } from '../components/ui'

const HERO = [['avocado', '@avocado', '#8fbf55', -1.5, 0.7, 0], ['apple', 'apple', '#d63a34', 0.1, 1.15, -0.4], ['carrot', 'carrot', '#f0812b', 1.55, 0.75, 0], ['kidney_beans', 'bowl', '#7c2a2a', -0.75, -0.75, 0.6], ['banana', 'banana', '#f6d23c', 0.85, -0.65, 0.5], ['broccoli', 'broccoli', '#3f8f46', 2, -0.85, -0.5], ['orange', 'orange', '#f59324', -2.1, -0.75, -0.5]]

export default function Login() {
  const { login } = useApp()
  const [mode, setMode] = useState('login'), [f, setF] = useState({ name: '', email: '', password: '' }), [err, setErr] = useState(''), [busy, setBusy] = useState(false)
  const reg = mode === 'register'
  const submit = async (e) => {
    e.preventDefault(); setBusy(true); setErr('')
    try { await login(await post(`/auth/${mode}`, reg ? f : { email: f.email, password: f.password })) } catch (x) { setErr(x.message); setBusy(false) }
  }
  const input = (k, label, type, auto) => <div><label className="label" htmlFor={k}>{label}</label><input id={k} className="field" type={type} required autoComplete={auto} minLength={k === 'password' && reg ? 8 : undefined} value={f[k]} onChange={(e) => setF({ ...f, [k]: e.target.value })} />{k === 'password' && reg && <p className="text-sm text-soft mt-1">At least 8 characters</p>}</div>
  return (
    <div className="min-h-dvh lg:grid lg:grid-cols-[1.25fr_1fr] bg-deep">
      <section className="relative h-72 lg:h-dvh text-white" style={{ background: 'radial-gradient(80% 60% at 50% 45%, #245a74 0%, #10283a 75%)' }}>
        <Stage camera={{ position: [0, 0.4, 5.6], fov: 42 }} label="Rotating 3D foods">
          <group scale={0.82} position={[0, 0.62, 0]}>{HERO.map(([id, model, color, x, y, z], i) => <Float key={id} speed={1.6} rotationIntensity={0.9} floatIntensity={0.7} position={[x, y, z]}><FoodModel food={{ id, model, color }} position={[0, -0.4, 0]} rotation={[0.15, i, 0]} /></Float>)}</group>
          <OrbitControls enableZoom={false} enablePan={false} autoRotate autoRotateSpeed={0.5} minPolarAngle={1.1} maxPolarAngle={1.9} />
        </Stage>
        <div className="absolute left-6 right-6 bottom-5 lg:left-12 lg:bottom-12 pointer-events-none"><h1 className="text-3xl lg:text-5xl font-extrabold leading-[1.05] max-w-xl">See what your food does for your body</h1><p className="hidden lg:block mt-3 text-white/80 max-w-md text-lg">Log a meal in your own words, explore the body in 3D, and get a plan with the reasons behind it.</p></div>
      </section>
      <section className="bg-mist grid place-items-center p-6 min-h-[calc(100dvh-18rem)] lg:min-h-dvh">
        <form onSubmit={submit} className="w-full max-w-sm space-y-4">
          <h2 className="text-2xl font-bold">{reg ? 'Create your account' : 'Log in'}</h2>
          {err && <Problem text={err} />}
          {reg && input('name', 'Name', 'text', 'name')}{input('email', 'Email', 'email', 'email')}{input('password', 'Password', 'password', reg ? 'new-password' : 'current-password')}
          <button className="btn-main w-full" disabled={busy}>{busy ? 'Please wait…' : reg ? 'Create account' : 'Log in'}</button>
          <p className="text-soft">{reg ? 'Already have an account?' : 'New here?'} <button type="button" onClick={() => { setMode(reg ? 'login' : 'register'); setErr('') }} className="font-semibold text-leafdk underline min-h-11">{reg ? 'Log in' : 'Create an account'}</button></p>
        </form>
      </section>
    </div>
  )
}
