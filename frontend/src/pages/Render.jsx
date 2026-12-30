// Development only: draws one food at a time so tools/render_thumbs.py can save the pictures used in lists.
import { useSearchParams } from 'react-router-dom'
import Stage from '../three/Stage'
import Body3D from '../three/Body3D'
import FoodModel from '../three/FoodModel'
import { useFrame } from '@react-three/fiber'
import { useRef } from 'react'

function Done() { const n = useRef(0); useFrame(({ camera }) => { camera.lookAt(0, 0.42, 0); if (++n.current === 6) document.title = 'rendered' }); return null }
export default function Render() {
  const [q] = useSearchParams()
  if (q.get('parts')) { // one picture of the body: ?parts=eyes,skin&focus=eyes&effect=benefit
    const scene = { parts: q.get('parts') === '-' ? [] : q.get('parts').split(','), subject: { type: 'nutrient', color: '#' + (q.get('color') ?? 'ffb347') } }, focus = q.get('focus')
    return <div className="stage rounded-none!" style={{ width: '100vw', height: '100vh' }}><Stage camera={{ position: [0.6, 1, 4], fov: 30, near: 0.02 }}><Body3D scene={scene} step={focus ? { part: focus, effect: q.get('effect') ?? 'benefit' } : null} tour={!!focus} /></Stage></div>
  }
  const food = { id: q.get('id'), model: q.get('model'), color: '#' + q.get('color') }
  return <div style={{ width: 256, height: 256 }}><Stage camera={{ position: [1.05, 1.15, 1.9], fov: 38 }}><FoodModel food={food} /><Done /></Stage></div>
}
