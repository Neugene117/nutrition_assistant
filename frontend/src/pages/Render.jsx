// Development only: draws one food at a time so tools/render_thumbs.py can save the pictures used in lists.
import { useSearchParams } from 'react-router-dom'
import Stage from '../three/Stage'
import FoodModel from '../three/FoodModel'
import { useFrame } from '@react-three/fiber'
import { useRef } from 'react'

function Done() { const n = useRef(0); useFrame(({ camera }) => { camera.lookAt(0, 0.42, 0); if (++n.current === 6) document.title = 'rendered' }); return null }
export default function Render() {
  const [q] = useSearchParams()
  const food = { id: q.get('id'), model: q.get('model'), color: '#' + q.get('color') }
  return <div style={{ width: 256, height: 256 }}><Stage camera={{ position: [1.05, 1.15, 1.9], fov: 38 }}><FoodModel food={food} /><Done /></Stage></div>
}
