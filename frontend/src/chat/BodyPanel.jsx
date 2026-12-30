import { Pause, Play, SkipForward, Square, Volume2, VolumeX } from 'lucide-react'
import Stage from '../three/Stage'
import Body3D from '../three/Body3D'

export const PART = { brain: 'Brain', eyes: 'Eyes', heart: 'Heart', blood: 'Blood', bones: 'Bones', teeth: 'Teeth', muscles: 'Muscles', lungs: 'Lungs', stomach: 'Stomach', pancreas: 'Pancreas', gut: 'Intestines', liver: 'Liver', kidneys: 'Kidneys', skin: 'Skin', mouth: 'Mouth' }
const MARK = { benefit: ['Supports', 'text-emerald-300'], harm: ['Too much', 'text-orange-300'], low: ['Too little', 'text-sky-300'] }
const Btn = ({ label, on, children }) => <button aria-label={label} title={label} onClick={on} className="grid place-items-center size-10 rounded-full bg-white/10 hover:bg-white/20 transition-colors">{children}</button>

/** The 3D body. It is a quiet glass figure until an answer brings parts of the body into view. */
export default function BodyPanel({ scene, tour, className = '' }) {
  const s = tour.step, mark = s && MARK[s.effect]
  return (
    <section aria-label="3D human body" data-parts={scene?.parts.join(' ') ?? ''} data-step={tour.i} className={`body3d relative overflow-hidden text-white ${className}`}>
      <Stage calm={!scene} camera={{ position: [0.9, 1.1, 5], fov: 30, near: 0.02 }} label={scene ? `3D human body showing ${scene.parts.map((p) => PART[p].toLowerCase()).join(', ')}` : '3D human body'}><Body3D scene={scene} step={s} tour={tour.playing} /></Stage>
      {scene && !tour.playing && <div key={scene.title} className="rise absolute inset-x-0 top-0 p-4 sm:p-5 pointer-events-none"><h2 className="font-bold text-base sm:text-lg leading-snug">{scene.title}</h2><p className="text-sm text-white/65 mt-0.5">{scene.parts.length > 9 ? 'Whole body' : scene.parts.map((p) => PART[p]).join(', ')}</p></div>}
      {tour.playing && (
        <div className="absolute inset-x-0 bottom-0 p-4 sm:p-5 pt-16! bg-gradient-to-t from-[#071720] via-[#071720]/80 to-transparent">
          <div key={tour.i} className="rise max-h-[30dvh] overflow-auto" aria-live={tour.muted || !tour.hasVoice ? 'polite' : 'off'}>
            {mark && <p className={`text-sm font-semibold ${mark[1]}`}>{mark[0]}: {PART[s.part].toLowerCase()}</p>}
            <h2 className="font-bold text-lg leading-snug">{s.title}</h2><p className="text-white/85 mt-1 leading-relaxed text-[15px]">{s.text.replaceAll('**', '')}</p>
          </div>
          <div className="flex items-center gap-2 mt-3">
            {tour.paused ? <Btn label="Continue" on={tour.resume}><Play size={18} /></Btn> : <Btn label="Pause" on={tour.pause}><Pause size={18} /></Btn>}
            {tour.i + 1 < tour.count && <Btn label="Next part" on={() => tour.go(tour.i + 1)}><SkipForward size={18} /></Btn>}
            {tour.hasVoice && <Btn label={tour.muted ? 'Turn voice on' : 'Turn voice off'} on={tour.mute}>{tour.muted ? <VolumeX size={18} /> : <Volume2 size={18} />}</Btn>}
            <Btn label="Stop explanation" on={tour.stop}><Square size={16} /></Btn>
            <div className="flex-1 h-1 rounded-full bg-white/15 ml-2 overflow-hidden" role="progressbar" aria-valuemin={1} aria-valuemax={tour.count} aria-valuenow={tour.i + 1} aria-label="Explanation progress"><div className="bar-fill h-full rounded-full bg-emerald-300" style={{ width: `${((tour.i + 1) / tour.count) * 100}%` }} /></div>
          </div>
        </div>
      )}
    </section>
  )
}
