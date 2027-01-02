// Development only: one food or one view of the body on its own, for checks and pictures.
import { useSearchParams } from 'react-router-dom'
import { OrbitControls } from '@react-three/drei'
import Stage from '../three/Stage'
import Body3D from '../three/Body3D'
import FoodModel from '../three/FoodModel'

export default function Render() {
  const [q] = useSearchParams()
  if (q.get('parts')) { // the body: ?parts=eyes,skin&focus=eyes&effect=benefit&food=mango
    const food = q.get('food'), scene = q.get('parts') === '-' ? null : { parts: q.get('parts').split(','), subject: food ? { type: 'food', id: food, color: '#' + (q.get('color') ?? 'f2a53a') } : { type: 'nutrient', color: '#' + (q.get('color') ?? 'ffb347') } }, focus = q.get('focus')
    return <div className="body3d paper relative" style={{ width: '100vw', height: '100vh' }}><Stage camera={{ position: [0.9, 1.1, 5], fov: 30, near: 0.02 }}><Body3D scene={scene} food={food} step={focus ? { part: focus, effect: q.get('effect') ?? 'benefit' } : null} tour={!!focus} /></Stage></div>
  }
  const ids = (q.get('ids') ?? 'apple').split(','), a = +(q.get('a') ?? 0.2), h = +(q.get('h') ?? 1.5), z = +(q.get('z') ?? 3.2) // foods: ?ids=apple,burger&a=angle&h=height&z=distance
  return <div className="grid" style={{ gridTemplateColumns: `repeat(${Math.min(ids.length, +(q.get('n') ?? 5))}, 1fr)` }}>{ids.map((id) => <div key={id} className="paper relative" style={{ height: +(q.get('px') ?? 300) }}><Stage studio still camera={{ position: [Math.sin(a) * z, h, Math.cos(a) * z], fov: 27 }} dpr={1}><FoodModel id={id} fit={1.3} /><OrbitControls target={[0, 0.38, 0]} /></Stage><p className="absolute left-2 top-1 text-sm">{id}</p></div>)}</div>
}
