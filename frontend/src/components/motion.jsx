import { useEffect, useLayoutEffect, useRef, useState } from 'react'
import { animate, motion, useReducedMotion } from 'motion/react'

/* The movements of the app. They follow real things: type stretches like the lines of a package, numbers roll like a counter, food is put down with weight. */
export const OUT = [0.16, 1, 0.3, 1], SPRING = { type: 'spring', stiffness: 420, damping: 36, mass: 0.9 }, SOFT = { type: 'spring', stiffness: 170, damping: 24 }

/** A number that counts to its new value. */
export function Roll({ value, format = (v) => Math.round(v).toLocaleString('en'), className = '', from = null }) {
  const ref = useRef(), at = useRef(from ?? value), still = useReducedMotion(), f = useRef(format); f.current = format
  useLayoutEffect(() => { ref.current.textContent = f.current(at.current) }, [])
  useEffect(() => {
    if (value == null || Number.isNaN(+value)) { ref.current.textContent = '–'; return }
    if (still || at.current == null || Number.isNaN(+at.current)) { at.current = +value; ref.current.textContent = f.current(+value); return }
    const c = animate(+at.current, +value, { duration: 0.85, ease: OUT, onUpdate: (v) => { at.current = v; if (ref.current) ref.current.textContent = f.current(v) }, onComplete: () => { at.current = +value; if (ref.current) ref.current.textContent = f.current(+value) } })
    return () => c.stop()
  }, [value, still])
  return <span ref={ref} className={`num ${className}`} />
}

const cache = {}
/** Widths of a text at 100 px in the narrowest, the normal and the widest cut of the typeface. */
function widths(text, weight) {
  const key = weight + text; if (cache[key]) return cache[key]
  const p = document.createElement('span'); p.textContent = text
  p.style.cssText = `position:absolute;visibility:hidden;white-space:nowrap;font:${weight} 100px "Archivo Variable",Arial;letter-spacing:-.045em;word-spacing:.07em`; document.body.append(p)
  const w = [62, 100, 125].map((s) => { p.style.fontStretch = `${s}%`; return p.getBoundingClientRect().width }); p.remove()
  if (document.fonts?.check('900 20px "Archivo Variable"')) cache[key] = w
  return w
}
/** A line of type that fills its width exactly, like the big words on a package: narrow letters for long names, wide letters for short ones. */
export function Fit({ text, max = 200, min = 30, weight = 900, as: Tag = 'h1', className = '', ...rest }) {
  const box = useRef(), [s, set] = useState(null), [open, setOpen] = useState(false)
  useLayoutEffect(() => {
    const fit = () => {
      if (!box.current) return
      const c = box.current.clientWidth, [a, b, d] = widths(text, weight), size = Math.max(min, Math.min(max, (c / a) * 100)), want = (c / size) * 99.2
      set({ size, w: Math.max(62, Math.min(125, want <= b ? 62 + (38 * (want - a)) / (b - a) : 100 + (25 * (want - b)) / (d - b))) })
    }
    fit(); document.fonts?.ready.then(fit); const o = new ResizeObserver(fit); o.observe(box.current); return () => o.disconnect()
  }, [text, max, min, weight])
  useEffect(() => { setOpen(false); const t = requestAnimationFrame(() => requestAnimationFrame(() => setOpen(true))); return () => cancelAnimationFrame(t) }, [text])
  return <div ref={box} className={className} {...rest}><Tag key={text} style={{ fontSize: s?.size, fontStretch: `${open ? s?.w : 62}%`, fontWeight: weight, letterSpacing: '-.045em', wordSpacing: '.07em', lineHeight: 0.84, whiteSpace: 'nowrap', transition: 'font-stretch .75s cubic-bezier(.16,1,.3,1)' }}>{text}</Tag></div>
}

/** Several lines of one size that all fill the same width: a block of type like the front of a package. */
export function Block({ lines, max = 200, as: Tag = 'h1', className = '', delay = 0, of }) {
  const own = useRef(), box = of ?? own, [s, set] = useState(null), [open, setOpen] = useState(false)
  useLayoutEffect(() => {
    const fit = () => {
      if (!box.current) return
      const c = box.current.clientWidth, w = lines.map((l) => widths(l, 900)), size = Math.min(max, (c / Math.max(...w.map((x) => x[0]))) * 100), want = (c / size) * 99.4
      set({ size, w: w.map(([a, b, d]) => Math.max(62, Math.min(125, want <= b ? 62 + (38 * (want - a)) / (b - a) : 100 + (25 * (want - b)) / (d - b)))) })
    }
    fit(); document.fonts?.load('900 20px "Archivo Variable"').then(fit); const o = new ResizeObserver(fit); o.observe(box.current); const t = setTimeout(() => setOpen(true), 60 + delay); return () => { o.disconnect(); clearTimeout(t) }
  }, [lines.join('|'), max]) // eslint-disable-line react-hooks/exhaustive-deps
  return <div ref={box} className={className}><Tag aria-label={lines.join(' ')} style={{ fontSize: s?.size, fontWeight: 900, letterSpacing: '-.045em', wordSpacing: '.07em', lineHeight: 0.88, whiteSpace: 'nowrap' }}>{lines.map((l, i) => <span key={l} aria-hidden className="block" style={{ fontStretch: `${open ? s?.w[i] : 62}%`, transition: `font-stretch 1.25s cubic-bezier(.16,1,.3,1) ${i * 0.09}s` }}>{l}</span>)}</Tag></div>
}

/** Text that is printed from the top down, like a label that comes out of the printer. */
export function Print({ on = true, lines = 6, children, className = '' }) {
  const still = useReducedMotion()
  if (!on || still) return <div className={className}>{children}</div>
  return <motion.div className={className} initial={{ clipPath: 'inset(0% -8% 100% -8%)', y: -10 }} animate={{ clipPath: 'inset(0% -8% -4% -8%)', y: 0 }} transition={{ duration: Math.min(1.5, 0.45 + lines * 0.055), ease: [0.3, 0.1, 0.2, 1] }}>{children}</motion.div>
}

/** Three lines of a label that are being written: the sign for "working on it". */
export const Writing = ({ label = 'Thinking…', className = '' }) => (
  <div role="status" className={`w-24 space-y-1.5 ${className}`}><span className="sr-only">{label}</span>{[[9, 0], [5, 0.16], [2, 0.32]].map(([h, d]) => <i key={h} className="chew block bg-ink" style={{ height: h, animationDelay: `${d}s` }} />)}</div>
)
export const go = (fn) => (document.startViewTransition && !matchMedia('(prefers-reduced-motion: reduce)').matches ? document.startViewTransition(fn) : fn())
