import { useCallback, useRef } from 'react'
import { AnimatePresence, motion } from 'motion/react'
import { Pause, Play, SkipForward, Square, Volume2, VolumeX } from 'lucide-react'
import Stage, { graphics } from '../three/Stage'
import Body3D from '../three/Body3D'
import { OUT } from '../components/motion'

export const PART = { brain: 'Brain', eyes: 'Eyes', heart: 'Heart', blood: 'Blood', bones: 'Bones', teeth: 'Teeth', muscles: 'Muscles', lungs: 'Lungs', stomach: 'Stomach', pancreas: 'Pancreas', gut: 'Intestines', liver: 'Liver', kidneys: 'Kidneys', skin: 'Skin', mouth: 'Mouth' }
const MARK = { benefit: ['Supports', 'text-leaf'], harm: ['Too much', 'text-tomato'], low: ['Too little', 'text-water'] }
const Btn = ({ label, on, children }) => <button aria-label={label} title={label} onClick={on} className="grid place-items-center size-11 rounded-full hover:bg-ink hover:text-white transition-colors duration-200 active:scale-90">{children}</button>

/** The 3D body. A person stands there quietly until an answer brings parts of the body into view. */
export default function BodyPanel({ scene, tour, food, className = '' }) {
  const s = tour.step, mark = s && MARK[s.effect], soft = graphics() !== 'gpu'
  const lift = useRef(0); if (!tour.playing) lift.current = 0
  const card = useCallback((el) => { // the 3D view has to know how much of it is covered by the card
    if (!el) return
    const look = () => { lift.current = el.offsetHeight + 20 }, o = new ResizeObserver(look); look(); o.observe(el); return () => { o.disconnect(); lift.current = 0 }
  }, [])
  return (
    <section aria-label="3D human body" data-parts={scene?.parts.join(' ') ?? ''} data-step={tour.i} className={`body3d paper relative overflow-hidden ${className}`}>
      <Stage still={soft && !scene} awake={tour.playing} camera={{ position: [0.9, 1.1, 5], fov: 30, near: 0.02 }} label={scene ? `3D human body showing ${scene.parts.map((p) => PART[p].toLowerCase()).join(', ')}` : '3D human body'}><Body3D scene={scene} step={s} tour={tour.playing} food={food} lift={lift} /></Stage>
      <AnimatePresence mode="wait">{scene && !tour.playing && <motion.div key={scene.title} initial={{ opacity: 0, x: 24 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -14, transition: { duration: 0.18 } }} transition={{ duration: 0.6, ease: OUT }} className="absolute inset-x-0 top-0 p-4 sm:p-7 pointer-events-none"><h2 className="text-[1.3rem]! sm:text-[2rem]! leading-none! font-extrabold! tracking-[-.035em]! max-w-[11em]">{scene.title}</h2><p className="mt-1.5 sm:mt-2.5 text-[.95rem] sm:text-[1.05rem] leading-snug max-w-[38%]">{scene.parts.length > 9 ? 'Whole body' : scene.parts.map((p) => PART[p]).join(', ')}</p></motion.div>}</AnimatePresence>
      <AnimatePresence>{tour.playing && (
        <motion.div ref={card} initial={{ y: '106%' }} animate={{ y: 0 }} exit={{ y: '106%' }} transition={{ duration: 0.62, ease: OUT }} className="absolute inset-x-0 bottom-0 sm:inset-x-5 sm:bottom-5 sheet px-4 sm:px-6 pt-4 pb-2.5">
          <div className="flex gap-1.5 mb-4" role="progressbar" aria-valuemin={1} aria-valuemax={tour.count} aria-valuenow={tour.i + 1} aria-label="Explanation progress">{Array.from({ length: tour.count }, (_, k) => <i key={k} className="h-1.5 flex-1 bg-line overflow-hidden"><b className="block h-full bg-ink origin-left transition-transform duration-700 ease-out" style={{ transform: `scaleX(${k <= tour.i ? 1 : 0})` }} /></i>)}</div>
          <div className="max-h-[27dvh] overflow-auto" aria-live={tour.muted || !tour.hasVoice ? 'polite' : 'off'}>
            <AnimatePresence mode="wait" initial={false}><motion.div key={tour.i} initial={{ opacity: 0, x: 20 }} animate={{ opacity: 1, x: 0 }} exit={{ opacity: 0, x: -12, transition: { duration: 0.12 } }} transition={{ duration: 0.45, ease: OUT }}>
              {mark && <p className={`font-bold ${mark[1]}`}>{mark[0]}: {PART[s.part].toLowerCase()}</p>}
              <h2 className="text-[1.35rem]! font-extrabold!">{s.title}</h2><p className="mt-1.5 leading-snug">{s.text.replaceAll('**', '')}</p></motion.div></AnimatePresence>
          </div>
          <div className="flex items-center gap-1 mt-2 -ml-2.5">
            {tour.paused ? <Btn label="Continue" on={tour.resume}><Play size={19} /></Btn> : <Btn label="Pause" on={tour.pause}><Pause size={19} /></Btn>}
            {tour.i + 1 < tour.count && <Btn label="Next part" on={() => tour.go(tour.i + 1)}><SkipForward size={19} /></Btn>}
            {tour.hasVoice && <Btn label={tour.muted ? 'Turn voice on' : 'Turn voice off'} on={tour.mute}>{tour.muted ? <VolumeX size={19} /> : <Volume2 size={19} />}</Btn>}
            <Btn label="Stop explanation" on={tour.stop}><Square size={17} /></Btn>
          </div>
        </motion.div>
      )}</AnimatePresence>
    </section>
  )
}
