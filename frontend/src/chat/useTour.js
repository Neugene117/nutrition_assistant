import { useCallback, useEffect, useMemo, useRef, useState } from 'react'

const synth = typeof window !== 'undefined' ? window.speechSynthesis : null
/** A clear English voice, first one that is installed on the computer and works without internet. */
function voice() {
  const v = synth?.getVoices().filter((x) => /^en/i.test(x.lang)) ?? [], rank = (x) => (/natural|neural/i.test(x.name) ? 4 : 0) + (x.localService ? 2 : 0) + (/zira|aria|jenny|samantha|google us/i.test(x.name) ? 1 : 0)
  return v.sort((a, b) => rank(b) - rank(a))[0]
}

/** Plays the steps of a scene one after another. The voice sets the pace; without a voice, or when muted, the reading time does. */
export function useTour(scene) {
  const [i, setI] = useState(-1), [paused, setPaused] = useState(false), [muted, setMuted] = useState(false), [hasVoice, setHasVoice] = useState(() => !!voice())
  const steps = useMemo(() => scene?.steps ?? [], [scene]), run = useRef(0), playing = i >= 0
  useEffect(() => { if (!synth) return; const f = () => setHasVoice(!!voice()); f(); synth.addEventListener?.('voiceschanged', f); return () => { synth.removeEventListener?.('voiceschanged', f); synth.cancel() } }, [])
  const stop = useCallback(() => { run.current++; synth?.cancel(); setI(-1); setPaused(false) }, [])
  useEffect(() => { stop() }, [scene, stop])
  const start = useCallback(() => { setPaused(false); setI(0) }, [])

  useEffect(() => {
    if (!playing || paused) return
    const me = ++run.current, step = steps[i]; let timer
    const next = () => { if (run.current === me) { run.current++; if (i + 1 < steps.length) setI(i + 1); else { setI(-1) } } }
    const text = step.say || step.text, read = 1600 + text.split(/\s+/).length * 370, v = !muted && voice()
    if (v) {
      synth.cancel()
      // short sentences: Chrome stops a single long utterance after about fifteen seconds
      const parts = text.split(/(?<=[.!?])\s+/); let said = false
      parts.forEach((p, k) => {
        const u = new SpeechSynthesisUtterance(p.trim()); u.voice = v; u.lang = v.lang; u.rate = 0.98; u.onstart = () => { said = true }
        if (k === parts.length - 1) u.onend = () => { timer = setTimeout(next, 650) }
        u.onerror = (e) => { if (!/interrupted|canceled/.test(e.error)) { clearTimeout(timer); timer = setTimeout(next, read) } }
        synth.speak(u)
      })
      timer = setTimeout(() => { if (!said) { synth.cancel(); timer = setTimeout(next, Math.max(0, read - 4000)) } }, 4000) // the voice never started
    } else timer = setTimeout(next, read)
    return () => { run.current++; clearTimeout(timer); synth?.cancel() }
  }, [i, playing, paused, muted, steps])

  return { i, step: playing ? steps[i] : null, count: steps.length, playing, paused, muted, hasVoice, start, stop, pause: () => setPaused(true), resume: () => setPaused(false), mute: () => setMuted((m) => !m), go: (k) => { setPaused(false); setI(Math.max(0, Math.min(steps.length - 1, k))) } }
}
